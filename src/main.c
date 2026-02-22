#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>

/* ---- Forward declarations ---- */
void compute_serial(double *X, double *y, double *grad, long N, int D);
void compute_atomic(double *X, double *y, double *grad, long N, int D);
void compute_manual_reduction(double *X, double *y, double *grad, long N, int D);

/* ---- Schedule parsing ---- */
static void set_schedule_from_string(const char *s) {
    omp_sched_t kind = omp_sched_static;
    int chunk = 0;

    if (!s) {
        omp_set_schedule(kind, chunk);
        return;
    }

    char sched_copy[64];
    strncpy(sched_copy, s, sizeof(sched_copy) - 1);
    sched_copy[sizeof(sched_copy) - 1] = '\0';

    char *token = strtok(sched_copy, ",");
    char *chunk_str = strtok(NULL, ",");

    if (token) {
        if (strcmp(token, "dynamic") == 0)
            kind = omp_sched_dynamic;
        else if (strcmp(token, "guided") == 0)
            kind = omp_sched_guided;
        else
            kind = omp_sched_static;
    }

    if (chunk_str)
        chunk = atoi(chunk_str);

    omp_set_schedule(kind, chunk);
}

/* ---- Main ---- */
int main(int argc, char *argv[]) {
    long N = 1000000;
    int D = 64;
    const char *schedule = "static";

    /* Args: N D [schedule]
       Priority:
       1️⃣ CLI argument
       2️⃣ OMP_SCHEDULE env var
       3️⃣ Default = static
    */
    if (argc > 1) N = atol(argv[1]);   // samples
    if (argc > 2) D = atoi(argv[2]);   // dimension

    if (argc > 3) {
        schedule = argv[3];
    } else {
        const char *env_sched = getenv("OMP_SCHEDULE");
        if (env_sched && env_sched[0] != '\0')
            schedule = env_sched;
    }

    set_schedule_from_string(schedule);

    printf("Samples: %ld | Dimension: %d | Schedule: %s\n", N, D, schedule);

    double *X = (double*)malloc((size_t)N * (size_t)D * sizeof(double));
    double *y = (double*)malloc((size_t)N * sizeof(double));
    double *grad = (double*)malloc((size_t)D * sizeof(double));

    if (!X || !y || !grad) {
        fprintf(stderr, "malloc failed\n");
        free(X); free(y); free(grad);
        return 1;
    }

    /* Synthetic repeatable data */
    for (long i = 0; i < N * (long)D; i++) X[i] = 1.0;
    for (long i = 0; i < N; i++) y[i] = (double)D;

    double start, end;

    start = omp_get_wtime();
    compute_serial(X, y, grad, N, D);
    end = omp_get_wtime();
    printf("Serial Time:  %.6f sec\n", end - start);

    start = omp_get_wtime();
    compute_atomic(X, y, grad, N, D);
    end = omp_get_wtime();
    printf("Atomic Time:  %.6f sec\n", end - start);

    start = omp_get_wtime();
    compute_manual_reduction(X, y, grad, N, D);
    end = omp_get_wtime();
    printf("Manual Time:  %.6f sec\n", end - start);

    free(X);
    free(y);
    free(grad);

    return 0;
}

/* ---- Serial version ---- */
void compute_serial(double *X, double *y, double *grad, long N, int D) {
    for (int j = 0; j < D; j++) grad[j] = 0.0;

    for (long i = 0; i < N; i++) {
        for (int j = 0; j < D; j++) {
            grad[j] += X[i * D + j];
        }
    }
}

/* ---- Atomic version ---- */
void compute_atomic(double *X, double *y, double *grad, long N, int D) {
    for (int j = 0; j < D; j++) grad[j] = 0.0;

    #pragma omp parallel for schedule(runtime)
    for (long i = 0; i < N; i++) {
        for (int j = 0; j < D; j++) {
            #pragma omp atomic
            grad[j] += X[i * D + j];
        }
    }
}

/* ---- Manual reduction ---- */
void compute_manual_reduction(double *X, double *y, double *grad, long N, int D) {
    for (int j = 0; j < D; j++) grad[j] = 0.0;

    #pragma omp parallel
    {
        double *local_grad = (double*)calloc(D, sizeof(double));

        #pragma omp for schedule(runtime)
        for (long i = 0; i < N; i++) {
            for (int j = 0; j < D; j++) {
                local_grad[j] += X[i * D + j];
            }
        }

        #pragma omp critical
        {
            for (int j = 0; j < D; j++)
                grad[j] += local_grad[j];
        }

        free(local_grad);
    }
}
