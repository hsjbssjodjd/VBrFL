### Summary
Verilator 4.202 incorrectly emits a LATCH warning for a combinational always block where a for-loop with variable part-select fully assigns an output register.

### Description
1. Observed Behavior:
- When running verilator --lint-only -Wall on the provided module, Verilator issues a Warning-LATCH stating that a latch is inferred for signal b because not all control paths of the combinational always assign a value. However, in the case item that triggers the warning, b is fully assigned via a for-loop using variable part-selects that cover all bits, so no latch should be inferred.

2. Verilog Feature:
- SystemVerilog variable part-select [i*2+:2] inside a for-loop.
- Replication operator {2{...}}.
- Combinational always block (always @*).
- case statement.

3. Phase Analysis:
- The issue arises during Elaboration/static analysis (linting), after parsing but before simulation or code generation, where Verilator analyzes combinational assignments and incorrectly determines that b is not fully assigned in one case branch.

### Testcase (Verilog)
```verilog
module top (
    input  [2:0] a,
    input  [3:0] c,
    output reg [7:0] b
);
    integer i;
    always @* begin
        case (a)
            3'b001: begin
                for (i = 0; i < 4; i = i + 1)
                    b[i*2 +: 2] = {2{c[i]}};
            end
            default: b = 8'h00;
        endcase
    end
endmodule
```

### Affected_Files (C/C++)
[]