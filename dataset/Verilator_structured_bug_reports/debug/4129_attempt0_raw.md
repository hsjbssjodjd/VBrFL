### Summary
Verilator’s XML export omits the generate block label from the cell hierarchy path for instances inside a named generate block, producing an incorrect hier attribute.

### Description
1. Observed Behavior: In the generated XML, the <cells> section’s hier attribute for a submodule instantiated within a named generate-if block lacks the generate block label. For example, it outputs hier="test.submod_i" instead of the expected hier="test.some_gen.submod_i", which prevents matching VPI paths like test.some_gen.submod_i.some_sig.
2. Verilog Feature: Named generate-if block (begin : label) containing a module instantiation, and hierarchical name resolution for instances/signals (relevant to VPI paths).
3. Phase Analysis: Elaboration/Netlist export phase (XML emission). The parser succeeds and the netlist reflects the generate block (<begin name="some_gen">), but the XML cell hierarchy path construction during elaboration/export fails to include the generate block name.

### Testcase (Verilog)
```verilog
module submod;
    wire some_sig;
endmodule

module test;
    if (1) begin : some_gen
        submod submod_i();
    end
endmodule
```

### Affected_Files (C/C++)
[]