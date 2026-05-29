### Summary
Verilator incorrectly resolves a nonexistent hierarchical package identifier (foo::pkg::bar) by linking it to an existing symbol (pkg::bar) instead of reporting an error.

### Description
1. Observed Behavior: A reference to foo::pkg::bar, where package foo is empty and pkg::bar exists independently, is accepted without error. Verilator silently resolves foo::pkg::bar to pkg::bar even though foo::pkg does not exist. If a valid foo::pkg::bar does exist, it correctly takes precedence over pkg::bar.
2. Verilog Feature: SystemVerilog packages and the scope resolution operator (::) for hierarchical name lookup.
3. Phase Analysis: Elaboration (identifier/name resolution and symbol binding during compilation).

### Testcase (Verilog)
```verilog
package foo;
endpackage

package pkg;
    static int bar = 42;
endpackage

module top;
    initial begin
        $display("%0d", foo::pkg::bar);  // Should be an error: foo::pkg doesn't exist
    end
endmodule
```

### Affected_Files (C/C++)
[]