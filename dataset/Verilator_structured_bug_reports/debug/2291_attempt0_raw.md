### Summary
Verilator crashes with an internal error when compiling an if-else statement where one branch is empty and the condition uses a logical-not, e.g., if (!$feof(...)) ... else begin end.

### Description
1. Observed Behavior: Verilator aborts with “Verilator internal fault” during compilation of a module containing a clocked always block with an if-else where the condition includes a logical-not and the else branch exists (even if empty). The debug trace shows the failure around the constifyAllLint stage.
2. Verilog Feature: A clocked always block using nested if-else constructs, with a unary logical-not ‘!’ applied to $feof(f), and an else branch that may be empty.
3. Phase Analysis: RTL Optimization. The failure appears during AST constant folding/optimization (e.g., constifyAllLint in V3Const), likely related to logical-not simplification with an empty branch.

### Testcase (Verilog)
```verilog
module top(input clock);
    integer f;
    always @(posedge clock) begin
        if (!$feof(f)) begin
            $display("Doing stuff");
        end else begin
        end
    end
endmodule
```

### Affected_Files (C/C++)
["V3File.cpp", "V3ParseImp.cpp", "V3PreShell.cpp", "V3LinkCells.cpp", "V3LinkLevel.cpp", "V3Ast.cpp", "V3LinkDot.h", "V3LinkJump.cpp", "V3Param.cpp", "V3Dead.cpp", "V3Width.cpp", "V3Const.cpp", "V3Undriven.cpp", "V3AssertPre.cpp", "V3Assert.cpp", "V3SplitVar.cpp", "V3Inst.cpp", "V3Begin.cpp", "V3Tristate.cpp", "V3Unknown.cpp", "V3Inline.cpp", "V3Scope.cpp", "V3Case.cpp", "V3Task.cpp", "V3Name.cpp", "V3Unroll.cpp", "V3Slice.cpp", "V3Life.cpp", "V3Table.cpp", "V3Active.cpp", "V3Split.cpp", "V3SplitAs.cpp", "V3Gate.cpp", "V3Delayed.cpp", "V3ActiveTop.cpp", "V3Order.cpp", "V3GraphAcyc.cpp", "V3GraphAlg.cpp", "V3GenClk.cpp", "V3Clock.cpp", "V3LifePost.cpp", "V3Changed.cpp", "V3Descope.cpp", "V3Localize.cpp", "V3Combine.cpp", "V3Premit.cpp", "V3Expand.cpp", "V3Subst.cpp", "V3Reloop.cpp", "V3Depth.cpp", "V3Branch.cpp", "V3Cast.cpp", "V3CCtors.cpp", "V3CUse.cpp", "V3EmitCInlines.cpp", "V3EmitCSyms.cpp", "V3EmitC.cpp", "V3EmitXml.cpp", "V3StatsReport.cpp", "V3EmitMk.cpp", "V3Os.cpp"]