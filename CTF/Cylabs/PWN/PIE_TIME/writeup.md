# Pie Time

- **Category:** Binary Exploitation
- **Question:** https://learn.cylabacademy.org/library/490?page=1&difficulty=1&category=6
- **Difficulty:** Easy

\* This question is just a start of dealing with files when PIE is enabled.

## 1. Checksec

```console
$ checksec --file=./vuln
RELRO       STACK CANARY   NX           PIE           RPATH      RUNPATH
Full RELRO  Canary found   NX enabled   PIE enabled   No RPATH   No RUNPATH
```

Use checksec to let us know PIE is enabled (as the question suggests). Let's just start the file to see what we actually need to do to solve this question.

## 2. Run the program

```console
$ nc xebec.cylabacademy.net 25724
Address of main: 0x618b4453034c
Enter the address to jump to, ex => 0x12345: idk
Your input: 740a61625af0
Segfault Occurred, incorrect address.
```

It asks for the address to jump to, which is basically some "function" in the file that opens the flag. Let's check the source code.

## 3. Source code

```c
int win() {
  FILE *fptr;
  char c;

  printf("You won!\n");
  // Open file
  fptr = fopen("flag.txt", "r");
  if (fptr == NULL)
  {
      printf("Cannot open file.\n");
      exit(0);
  }

  // Read contents from file
  c = fgetc(fptr);
  while (c != EOF)
  {
      printf ("%c", c);
      c = fgetc(fptr);
  }

  printf("\n");
  fclose(fptr);
}
```

Now we know that we need to jump to the `win` function to print the flag. This suggests that we check the assembly code to find the address of `win`.

## 4. Find the address of win and main

```console
$ objdump -d -M intel vuln | grep "<win>"
00000000000012aa <win>:

$ objdump -d -M intel vuln | grep "<main>"
    11b8:       48 8d 3d 8d 01 00 00    lea    rdi,[rip+0x18d]        # 134c <main>
000000000000134c <main>:
    1399:       48 8d 05 ac ff ff ff    lea    rax,[rip+0xffffffffffffffac]        # 134c <main>
```

Now we have the address of `win`, which is `0x12aa`, and the address of `main`, which is `0x134c`. Let's try to answer the question.

## 5. First try

```console
$ nc xebec.cylabacademy.net 25724
Address of main: 0x6318a178634c
Enter the address to jump to, ex => 0x12345: 0x12aa
Your input: 12aa
Segfault Occurred, incorrect address.
```

Hmm, the answer is not correct, but we found something interesting. The address of `main` (which was `0x618b44…`) is now `0x6318…`, and the address of `main` we searched in the code is `0x134c`, which is very different. That's what PIE does to the address: it makes the address of a function different in every run.

## 6. How to deal with PIE

So how do we deal with this? The solution is simple:

- PIE makes a new address of the function based on base address + const. For example, if the addresses of `main` and `win` are 1 and 2 respectively, and const is 2, then `main` is now 3 and `win` is 4.
- So to answer this question, we need to find const and calculate the "new win".
- base address + const = new address, so const = new address - base address.

## 7. Calculate the new address of win

Luckily, the program also gives the new address of `main`, so we can calculate. Let's start the program again:

```console
$ nc xebec.cylabacademy.net 41938
Address of main: 0x64cb570c834c
Enter the address to jump to, ex => 0x12345:
```

The new address of `main` is now `0x64cb570c834c` and the base address of `main` is `0x134c`.

-> const = `0x64cb570c834c` - `0x134c` = `0x64cb570c7000`

The base address of `win` is `0x12aa`, so the new address of `win` is:

`0x12aa` + `0x64cb570c7000` = `0x64cb570c82aa`

## 8. Get the flag

Let's submit this answer:

```console
$ nc xebec.cylabacademy.net 41938
Address of main: 0x64cb570c834c
Enter the address to jump to, ex => 0x12345: 0x64cb570c82aa
Your input: 64cb570c82aa
You won!
academy{REDACTED}
```

Yay, we got the flag :))

## Notes

- Fact: the const we calculate will always have `000` as its last 3 digits. It is important to check this in some specific or difficult challenges.
- You can read more about PIE and do the challenge **PIE TIME 2**.
