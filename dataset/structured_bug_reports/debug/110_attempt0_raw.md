### Summary
Range direction handling is inverted due to passing an enum value to a boolean parameter, causing incorrect interpretation of array/vector ranges during parsing.

### Description
- Observed Behavior: The code passes ExpRange::range_dir_t::DOWNTO (an enum) to a function expecting a bool, leading to erroneous range direction interpretation (e.g., swapping "downto" vs "to" semantics). This likely results in inverted or incorrect array/vector index ordering when constructing subtypes.
- Verilog Feature: Vector/array range declarations and indexing (e.g., [msb:lsb] vs [lsb:msb]).
- Phase Analysis: Parsing

### Testcase (Verilog)
```verilog
module top;
    // Ascending and descending ranges to expose direction handling
    reg [0:7] asc;   // ascending range
    reg [7:0] desc;  // descending range

    initial begin
        asc  = 8'hA5; // 1010_0101
        desc = 8'hA5;

        // If range direction is misinterpreted, these mappings will not align
        if (asc[0] !== desc[7] || asc[7] !== desc[0]) begin
            $display("Range direction mismatch: asc[0]=%b desc[7]=%b asc[7]=%b desc[0]=%b",
                     asc[0], desc[7], asc[7], desc[0]);
        end else begin
            $display("Range direction appears consistent.");
        end
    end
endmodule
```

### Affected_Files (C/C++)
["vhdlpp/parse_misc.cc", "vhdlpp/vtype.cc"]