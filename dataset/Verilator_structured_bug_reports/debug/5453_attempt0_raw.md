### Summary
An error message in Verilator incorrectly cites SystemVerilog LRM section 7.2.1 instead of the correct 7.2.2 when reporting illegal default member values in structs/unions.

### Description
1. Observed Behavior: The compiler emits an error that references the wrong SystemVerilog LRM section (7.2.1). The correct section for the rule about default member values in packed structs and unpacked structs containing unions is 7.2.2.
2. Verilog Feature: SystemVerilog structs and unions with individual default member values, specifically:
   - Packed structs must not have individual default member initializers.
   - Unpacked structs that contain a union must not have individual default member initializers.
3. Phase Analysis: Elaboration (compile-time structural/type/width analysis), as indicated by the check occurring in V3Width.cpp.

### Testcase (Verilog)
```verilog
module top;
    typedef struct packed {
        logic [3:0] a = 4'hF;  // Default member value in packed struct (should trigger error)
    } S;
    S s;
endmodule
```

### Affected_Files (C/C++)
["src/V3Width.cpp"]