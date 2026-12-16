# archetypa

*ar-keh-TEE-pah*: "the original pattern".

**One description of a small MCU, and its whole toolchain generated from it.**

You describe a small microcontroller's instruction set once, in a declarative JSON file. archetypa generates from it:

1. an assembler and a disassembler,
2. an instruction-set simulator (ISS),
3. a compiler back end (instruction selection, accumulator/register allocation, calling convention, frame layout).

To add a new MCU you write a new description, not a new compiler.

## Why

Small accumulator-style cores (STM8, 8051, 6502, Z80, PIC and similar) fit mainstream compiler frameworks badly. LLVM assumes many uniform registers, so on these machines most of a back end ends up hand-written around the generated parts. SDCC supports many of these cores, but each port is written by hand.

Their small data widths also make full verification practical. An 8-bit instruction can be tested over every input, and a peephole rule over 8/16-bit values can be proved by enumeration or SMT. archetypa builds that checking into the generators: each generated tool is tested against an independent reference before it counts as done.

## Status

Early stage. The first target is the **STM8**.

| Phase | What                                        | Verified by                                         |
|-------|---------------------------------------------|-----------------------------------------------------|
| 1     | Description format and loader               | schema and consistency checks                       |
| 2     | Assembler and disassembler                  | round trips; vendor/SDCC binaries                   |
| 3     | Instruction-set simulator                   | exhaustive per-instruction tests; known programs    |
| 4     | Compiler back end (small language subset)   | compiled programs run in the ISS vs host reference  |
| 5     | Second target (6502 or 8051)                | same suite, no target-specific generator code       |
| 6     | Benchmarks                                  | code size and cycles vs SDCC                        |

See [docs/DESIGN.md](docs/DESIGN.md) for the design notes.

## Descriptions

Each MCU is one JSON file: state (registers, flags, memory spaces), encodings, assembly syntax, timing and ABI hints. Instruction semantics are written as short expressions in **Python syntax**, inside JSON strings:

```json
"sem": [
  "A = (A + M)[7:0]",
  "C = (A + M)[8]"
]
```

archetypa parses these with Python's `ast` module and walks the tree into its own register-transfer IR. They are **never executed** as Python. Only the syntax is borrowed; archetypa defines the meaning (fixed widths, bit slices, flags). The same IR drives the simulator, the assembler checks and the compiler's instruction selection.

## Requirements and tests

Python 3.12 or later, standard library only.

```sh
python3 -m unittest -v
```

## Sponsoring

archetypa is an independent project. If it is useful to you, you can support its development through [GitHub Sponsors](https://github.com/sponsors/lanserge).

## Licence

Copyright 2026 Serge Rabyking. Licensed under the [Apache License, Version 2.0](LICENSE).

**Generated output.** What archetypa generates from your description (assemblers, disassemblers, simulators, compiled code, and later RTL) is yours. archetypa claims no rights in it and puts no licence conditions on it. Some pieces of archetypa's own code or templates may be copied into the output. Those pieces stay under Apache-2.0 unless a notice says otherwise; if a later release ships hardware templates, they may use the Solderpad Hardware Licence v2.1, which is based on Apache-2.0.
