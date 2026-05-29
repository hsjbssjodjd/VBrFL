### Summary
vpi_iterate lacks support for iterating vpiInternalScope within generate blocks, preventing VPI traversal of generated scopes and instances.

### Description
- Observed Behavior: Calling vpi_iterate with vpiInternalScope on a module or a generate block scope does not return handles for internal scopes created by named generate blocks and generate-for loops. Users can only access these scopes by name (vpi_handle_by_name), not via iteration or indexing, which breaks hierarchical VPI traversal of generated namespaces and their children.
- Verilog Feature: Named generate blocks and generate-for loops (genvar, generate/endgenerate), and module instantiation within those scopes.
- Phase Analysis: VVP Runtime Execution (VPI API traversal at runtime fails to enumerate internal scopes created during elaboration).

### Testcase (Verilog)
```verilog
module arr #(parameter LENGTH = 0) ();
endmodule

module t;
    genvar i;
    generate
        begin : gen_loop
            for (i = 1; i <= 3; i = i + 1) begin : arr
                arr #(.LENGTH(i)) arr();
            end
        end
    endgenerate
endmodule
```

### Affected_Files (C/C++)
[]