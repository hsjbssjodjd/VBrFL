### Summary
Verilator triggers an internal error during elaboration when resolving a hierarchical reference inside a function that contains a named begin-end block.

### Description
1. Observed Behavior: Verilator fails with an internal error: "Couldn't resolve inlined scope 'accessor_block' in: mod_a.u_a_mon.accessor_block" originating from V3LinkDot.cpp:2304 when compiling code that includes a hierarchical reference inside a function with a named block.
2. Verilog Feature: SystemVerilog hierarchical references and named begin-end blocks inside functions, with a cross-module reference (mod_a.u_inner.x) from within a function defined in another module.
3. Phase Analysis: Elaboration (name/link resolution of hierarchical references), indicated by the error in V3LinkDot.cpp, which handles dot-link resolution.

### Testcase (Verilog)
```verilog
module mod_inner;
   logic x;
endmodule

module mod_a_mon;
   function void accessor();
      begin : accessor_block
         bit read_x = mod_a.u_inner.x;
      end
   endfunction
   initial accessor();
endmodule

module mod_a;
   mod_inner u_inner();
   mod_a_mon u_a_mon();
endmodule

module issue_2267_tb;
   mod_a mod_a();
endmodule
```

### Affected_Files (C/C++)
["V3LinkDot.cpp"]