### Summary
Tracing a design containing a parameterized SystemVerilog class causes a heap-buffer-overflow and crash in the Verilator tracing buffer during simulation.

### Description
- Observed Behavior: Executing a verilated binary with tracing enabled (--trace or --trace-fst) on a design that includes a parameterized class leads to a segmentation fault. AddressSanitizer reports a heap-buffer-overflow in VerilatedTraceBuffer<VerilatedVcdBuffer>::fullIData, writing 4 bytes past a 4-byte allocation during VCD/FST dumping.
- Verilog Feature: SystemVerilog parameterized class (class with parameters), typedef specialization, object construction, and use of $dumpfile/$dumpvars for tracing.
- Phase Analysis: VVP Runtime Execution (runtime tracing/dump during simulation, not during parsing or elaboration).

### Testcase (Verilog)
```verilog
class demo_class #(parameter int PARAM = 0);
endclass

module top;
    typedef demo_class #(.PARAM(0)) demo_class_t;
    demo_class_t driver;
    initial begin
        driver = new;
        $dumpfile("trace.vcd");
        $dumpvars(0);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["/usr/local/share/verilator/include/verilated_trace_imp.h", "/usr/local/share/verilator/include/verilated_vcd_c.h", "obj_dir/Vclass_param_crash__Syms.cpp", "obj_dir/Vclass_param_crash.h", "obj_dir/Vclass_param_crash__main.cpp"]