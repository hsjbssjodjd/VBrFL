### Summary
Icarus Verilog 10.2 crashes during elaboration when handling a malformed case statement inside an always block.

### Description
1. Observed Behavior: Compiling the provided Verilog causes a crash in PCase::elaborate_scope (elab_scope.cc) due to an invalid pointer dereference (variable "sp"). The input is syntactically invalid (an unterminated begin/end block within a case item), but instead of reporting an error, the compiler crashes.
2. Verilog Feature: Procedural always blocks with nested if statements and case statements (including a case item with a begin block that is missing its matching end).
3. Phase Analysis: Elaboration. The crash is reported in PCase::elaborate_scope, which runs during the elaboration phase after parsing.

### Testcase (Verilog)
```verilog
module issue_239_tb();
    b u_b();
endmodule

module b();
    reg x;
    always @(*) begin
        if (1'b0) begin
            case (1'b0)
            1'b0: begin
            end
            endcase
        end
    end
    always @(*) begin
        if (1'b0) begin
            case (1'b0)
            1'b0: begin
                if (1'b0) begin
                    x <= 1'b0;
                end
            end
            1'b1: begin
            end
            endcase
        end
    end
endmodule
```

### Affected_Files (C/C++)
["elab_scope.cc"]