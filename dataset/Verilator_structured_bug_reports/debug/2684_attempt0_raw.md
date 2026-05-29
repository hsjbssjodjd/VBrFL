### Summary
Verilator master incorrectly rejects static casts from packed structs to enums that previously compiled in version 4.105.

### Description
1. Observed Behavior: Compiling SystemVerilog code that performs a static cast from a packed struct to an enum now fails with an “Unsupported: static cast to ENUMDTYPE from STRUCTDTYPE” error on Verilator master, whereas Verilator 4.105 accepted the same code.
2. Verilog Feature: SystemVerilog static type casting from a packed struct to a packed enum (module port connection using an explicit type cast).
3. Phase Analysis: Elaboration (type/width inference). The error is reported during the width/type resolution pass, likely in V3Width, not during parsing or runtime.

### Testcase (Verilog)
```verilog
typedef struct packed { logic [1:0] q; } dest_sel_t;
typedef enum logic [1:0] { None=0, Aes=1, Hmac=2, Kmac=3 } keymgr_key_dest_e;

module callee(input keymgr_key_dest_e dest_sel_i);
endmodule

module top;
    dest_sel_t s;
    initial s.q = 2'b01;
    callee u(.dest_sel_i(keymgr_key_dest_e'(s)));
endmodule
```

### Affected_Files (C/C++)
["V3Width.cpp"]