CC = /opt/homebrew/opt/llvm/bin/clang
CFLAGS = -O2 -fopenmp -I/opt/homebrew/opt/llvm/include
LDFLAGS = -L/opt/homebrew/opt/llvm/lib -lomp -lm

all:
	$(CC) $(CFLAGS) src/main.c $(LDFLAGS) -o bin/bench

clean:
	rm -f bin/bench
