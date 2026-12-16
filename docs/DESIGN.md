# archetypa — design notes

Status: idea stage, 16/12/2026. Everything here is a starting position to be refined by building.

## The idea

Describe a small microcontroller's instruction set **once**, in one declarative file, and **generate** its toolchain from that file:

1. assembler and disassembler,
2. instruction-set simulator (ISS),
3. compiler back end (instruction selection, register/accumulator allocation, calling convention, frame layout),
4. later: optimisation rules found and proved by tooling (see "Later phase").

Adding a new MCU should mean writing a new description, not a new compiler.

## Why small MCUs, and why now

- Target niche: **small accumulator-style cores** — few registers, an accumulator plus index registers, banked or paged memory, zero-page / short addressing, odd addressing modes, 8/16-bit data. Examples: STM8, 8051, 6502/65C02, Z80, PIC, AVR at the bigger end.
- **LLVM fits them badly.** Its model assumes many uniform registers; on an accumulator machine almost everything becomes hand-written C++ around TableGen (calling conventions, frame lowering, ISel quirks). That was the lesson of the STM8 backend.
- **SDCC** covers several of these cores, but each port is hand-written.
- Small data widths make **exhaustive checking** possible: an 8-bit instruction's semantics can be tested over all inputs; peephole rules over 8/16-bit values can be proved by enumeration or SMT. Size and cycle counts are exact and easy to measure. This is what makes "generate, then verify" practical here when it is not on big CPUs.

## Prior art (position against it, don't reinvent blindly)

- **LLVM TableGen** — generates encodings, register classes, ISel patterns; the rest of a backend is hand-written.
- **CGEN** (GNU) — CPU description → assembler/disassembler/simulator.
- **ArchC** — SystemC-based architecture description → simulators and binary utilities.
- **nML / LISA** (Synopsys Processor Designer), **CodAL** (Codasip) — commercial ADLs generating toolchains for custom processors.
- **VADL** (TU Wien) — one specification → compiler, simulator, assembler and more.
- **SDCC** — hand-written multi-target C compiler for small MCUs.
- Optimisation side: superoptimisers **STOKE**, **Souper**; **Alive2** (proving LLVM peephole rewrites correct); **MLGO**; **CompilerGym**.

archetypa's niche: an **open**, small, modern description language aimed specifically at accumulator-style MCUs, generating a complete, verified toolchain, with the verification built into the generator rather than added later.

## The description (first sketch, to be designed properly)

One file per MCU (format to choose: a small DSL vs YAML/TOML + expressions; decide early, prefer something diffable and easy to parse). It needs:

- **State:** registers (width, aliases, flags with bit positions), memory spaces (sizes, banks/pages, memory-mapped I/O regions), reset state.
- **Encodings:** opcode bit patterns, operand fields, prefixes, variable length instructions.
- **Assembly syntax:** mnemonics, operand syntax per addressing mode, directives.
- **Semantics:** each instruction's effect in a small register-transfer language (reads, writes, flag computation), precise enough to generate both the simulator and the compiler's view of the instruction.
- **Timing:** cycles per instruction/addressing mode (for cost and benchmarking).
- **ABI hints:** calling convention, which registers are scratch/preserved, stack direction, how far zero-page/short addressing reaches.

The semantics language is the heart: the same semantics drive the ISS (execute them), the assembler checks (operand legality), and the compiler (instruction selection = matching IR patterns against semantics).

## Phases

1. **Description language + parser** for one real target (STM8 is the natural first: known territory, documented ISA). Minimal but real instruction subset.
2. **Assembler + disassembler** generated from it. Test: round trip (assemble → disassemble → assemble gives identical bytes) over the whole encoding space where feasible; compare against vendor/SDCC-produced binaries.
3. **ISS** generated from the semantics. Test: per-instruction exhaustive tests where widths allow; run known programs; cross-check against an existing emulator where one exists.
4. **Compiler back end** for a small language subset first (C subset or a small IR), instruction selection by matching semantics, simple allocation for accumulator machines. Test: compile → run in the generated ISS → compare with a host-compiled reference.
5. **Second target** (e.g. 6502 or 8051) to prove the description is general — anything that needed target-specific generator code is a finding.
6. Benchmarks: code size and cycles vs SDCC (and GCC where a port exists) on a fixed suite.

## Later phase (not part of the initial scope)

An **MCP tool** for agent-assisted optimisation: the agent proposes peephole rules, ISel patterns or calling-convention tweaks; the tool **proves** each rule (exhaustive simulation over 8/16-bit values or SMT) and **benchmarks** it before accepting; accepted rules go back into the description, so they apply to every target the pattern fits. Tools sketch: `compile`, `simulate`, `diff_asm`, `propose_rule`, `benchmark`. Rule: the agent only proposes; the tool checks.

## Decisions

- **Implementation language: Python** (16/12/2026). Standard library only for now; any dependency is agreed first and recorded with its licence. Speed-critical generated tools (e.g. the ISS) may later be emitted as C.
- **Description format: JSON** (16/12/2026), one file per MCU. JSON has no comments, so free text goes in `"doc"` fields.
- **Semantics: Python-syntax expressions in JSON strings** (16/12/2026), e.g. `"A = (A + M)[7:0]"`. They are parsed with `ast.parse`, checked against a whitelist of node types and lowered into archetypa's own RTL IR. They are never `eval`ed: the IR must stay data, because the simulator, the compiler (pattern matching), the checks and SMT proofs all need it. Only the syntax is borrowed, and archetypa defines the meaning:
  - values have fixed bit widths;
  - `x[hi:lo]` is a bit slice (hi first, as in HDLs) and `x[i]` is one bit;
  - `a if c else b` selects;
  - the statements of one instruction are **parallel**: every right-hand side reads the state from before the instruction.
- **Licence: Apache-2.0** (16/12/2026), for its explicit patent grant and because it is the norm in open silicon. Generated output belongs to the user (see README). If hardware templates or IP are ever shipped, Solderpad Hardware Licence v2.1 (based on Apache-2.0) is the intended licence for them.

## Open decisions

- Front end for phase 4: own small language, a C subset, or consume an existing IR.
