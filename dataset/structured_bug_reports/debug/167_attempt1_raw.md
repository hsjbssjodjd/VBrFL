### Summary
Compiling SystemVerilog code with a derived class (class inheritance) triggers an internal assertion failure in Icarus Verilog during elaboration.

### Description
1. Observed Behavior: When compiling a SystemVerilog class that extends another class, the compiler aborts with an internal assertion: "../ref/inherit_base.sv:51: assert: elab_scope.cc:503: failed assertion scope__". Simple (non-inherited) classes compile successfully; introducing inheritance causes the failure.
2. Verilog Feature: SystemVerilog class inheritance (extends), with virtual functions present in the base class.
3. Phase Analysis: Elaboration. The error originates from elab_scope.cc, indicating a failure in the elaboration phase rather than parsing or runtime execution.

### Testcase (Verilog)
```verilog
class s2p_pkt;
  bit [15:0] hdr = 16'd10;
  bit [15:0] pkt_pld = 16'd30;

  int beginbal1;
  int beginbal2;
  int beginbal3;
  int beginbal4;
  int beginbal5;

  virtual function bit [31:0] bit_pack();
    bit_pack = {hdr, pkt_pld};
  endfunction

  function void display();
    $display("base display: hdr=%0h pkt_pld=%0h", hdr, pkt_pld);
  endfunction
endclass

class s2p_err_pkt extends s2p_pkt;
endclass

module issue_167_tb;
  initial begin
    s2p_err_pkt p = new;
    p.display();
  end
endmodule
```

### Affected_Files (C/C++)
["elab_scope.cc"]