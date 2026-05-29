### Summary
Verilator incorrectly issues a CASEINCOMPLETE warning for a unique case statement when the case expression is an enum type and all enum literals are covered.

### Description
- Observed Behavior: Running Verilator with lint-only reports a CASEINCOMPLETE warning on a unique case over an enum, citing an uncovered example pattern (e.g., 0x6) that is not one of the enum’s declared values. The warning causes Verilator to exit with an error due to the warning.
- Verilog Feature: SystemVerilog enum types and unique case completeness checking.
- Phase Analysis: Elaboration (static semantic analysis/linting).

### Testcase (Verilog)
```verilog
module top;
    typedef enum logic [2:0] {S0, S1, S2, S3, S4, S5} state_t;
    state_t State;
    always_comb begin
        unique case (State)
            S0: ;
            S1: ;
            S2: ;
            S3: ;
            S4: ;
            S5: ;
        endcase
    end
endmodule
```

### Affected_Files (C/C++)
[]