### Summary
Verilator crashes with an internal error ("Can't locate varref scope") when compiling a SystemVerilog interface task that performs a nonblocking (delayed) concatenation assignment.

### Description
1. Observed Behavior:
   - Compiling the provided SystemVerilog code triggers an internal error:
     "Internal Error: V3Scope.cpp:72: Can't locate varref scope" with the caret pointing to the task input "packed_in" inside an interface task.
   - The error occurs in instance 't.ifc' during compilation.

2. Verilog Feature:
   - SystemVerilog interface with a parameter and localparam.
   - A static task defined inside the interface.
   - Nonblocking assignment (<=) to a concatenation of an interface variable and a local task variable.
   - Task input is a packed vector whose width depends on the interface parameters.

3. Phase Analysis:
   - The failure occurs during Elaboration/Scope Resolution (compile-time), not during parsing or simulation runtime, as indicated by the internal error originating from V3Scope.cpp.

### Testcase (Verilog)
```verilog
interface iface #(parameter DWIDTH = 32)();
  localparam TOTAL_PACKED_WIDTH = DWIDTH + 1;
  modport Tx(output sop, data, import unpack);
  logic sop;
  logic [DWIDTH - 1:0] data = '0;

  task static unpack(input logic [TOTAL_PACKED_WIDTH-1:0] packed_in, input logic sop_i);
    logic sop_nc;
    {data, sop_nc} <= packed_in;
    sop <= sop_i;
  endtask
endinterface

module t;
  iface ifc();
endmodule
```

### Affected_Files (C/C++)
["V3Scope.cpp"]