### Summary
Verilator generates conflicting C++ declarations when multiple modules export DPI-C tasks with the same name, leading to a host compiler error instead of reporting a proper Verilog-level diagnostic.

### Description
1. Observed Behavior: When two different modules both export a DPI-C task with the same name but different argument types, Verilator generates C++ code that defines two identical type aliases (using declarations) with different signatures for the same callback name. This results in a C++ compilation error due to conflicting declarations (e.g., duplicate using Vtop__Vcb_write_data_t with different parameter types in Vtop__Syms.h).

2. Verilog Feature: SystemVerilog DPI export of tasks (export "DPI-C" task ...), with the same exported name used in multiple modules.

3. Phase Analysis: Elaboration (code generation). The issue arises during DPI export resolution and name mangling in code generation, ultimately surfacing as a C++ compilation failure of the generated files.

### Testcase (Verilog)
```verilog
module sub1;
  export "DPI-C" task write_data;
  task write_data(input [2:0] iA, input [127:0] iD);
    begin
    end
  endtask
endmodule

module sub2;
  export "DPI-C" task write_data;
  task write_data(input [2:0] iA, input [31:0] iD);
    begin
    end
  endtask
endmodule

module issue_4301_tb;
  sub1 u1();
  sub2 u2();
  initial begin
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
["Vtop__Syms.h"]