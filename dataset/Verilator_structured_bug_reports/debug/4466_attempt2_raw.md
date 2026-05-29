### Summary
Verilator fails during elaboration to resolve a static member accessed via a package/class scope resolution on a parameterized SystemVerilog class, causing a “Can't find definition” error.

### Description
- Observed Behavior: The compiler emits an error “Can't find definition of scope/variable/func: 'm_t_inst'” when elaborating a reference like `uvm_callbacks#(uvm_report_object,uvm_callback)::m_t_inst.m_tw_cb_q`.
- Verilog Feature: SystemVerilog package/class scope resolution (`::`) combined with parameterized class specialization and access to a static class member, followed by a dotted field access on that static instance.
- Phase Analysis: Elaboration (name and scope resolution after parsing).

### Testcase (Verilog)
```verilog
package uvm_pkg;
  class uvm_report_object;
  endclass
  class uvm_callback;
  endclass

  class uvm_callbacks #(type TO = uvm_report_object, type CB = uvm_callback);
    static uvm_callbacks #(TO, CB) m_t_inst = new();
    int m_tw_cb_q = 1;
  endclass
endpackage

module issue_4466_tb;
  import uvm_pkg::*;
  int qr;
  initial begin
    qr = uvm_callbacks#(uvm_report_object,uvm_callback)::m_t_inst.m_tw_cb_q;
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]