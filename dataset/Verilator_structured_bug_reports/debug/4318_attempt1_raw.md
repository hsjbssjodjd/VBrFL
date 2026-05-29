### Summary
Verilator generates C++ with a duplicate variable declaration when a SystemVerilog class task contains multiple posedge event controls on a virtual interface signal, causing a C++ compilation error.

### Description
1. Observed Behavior: The generated C++ code fails to compile with “redeclaration of ‘CData __Vtrigprevexpr_...’” in the function emitted for the class task, triggered by having two identical event controls “@(posedge vif.clk)” in the same task.
2. Verilog Feature: SystemVerilog class with a virtual interface field and event controls using posedge on an interface signal.
3. Phase Analysis: Elaboration/Code Generation (the error arises in the C++ emitted by Verilator, during the host compiler step rather than during parsing or runtime execution).

### Testcase (Verilog)
```verilog
interface if_1;
  bit clk;
endinterface

class drv_c;
  virtual interface if_1 vif;
  task run();
    @(posedge vif.clk);
    @(posedge vif.clk);
  endtask
endclass

module issue_4318_tb;
  if_1 u_if_1();
  drv_c d_0;
  initial begin
    d_0 = new();
    d_0.vif = u_if_1;
    d_0.run();
  end
  initial begin
    u_if_1.clk = 0;
    forever #1 u_if_1.clk = ~u_if_1.clk;
  end
endmodule
```

### Affected_Files (C/C++)
["Vclk_blk___024unit__03a__03adrv_c__Vclpkg__DepSet_h69446cda__0.cpp"]