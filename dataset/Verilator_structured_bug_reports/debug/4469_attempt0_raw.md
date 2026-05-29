### Summary
Verilator reports an unsupported operation when statically casting from a SystemVerilog streaming expression to an enum type.

### Description
1. Observed Behavior: Compilation fails with “%Error-UNSUPPORTED” when a static cast attempts to convert a streaming expression (using the {<< bit { … }} operator) into a UVM enumeration type. The error indicates “Unsupported: static cast to ENUMDTYPE from STREAMDTYPE.”
2. Verilog Feature: SystemVerilog static cast to enum types combined with the streaming operator ({<< bit { … }}).
3. Phase Analysis: Elaboration. The error arises during type checking after parsing, where the compiler determines the source expression is a streaming type and rejects casting it to an enum.

### Testcase (Verilog)
```verilog
module top;
    typedef enum bit [1:0] { RESP_OK = 0, RESP_ERR = 1, RESP_OTHER = 2 } response_e;
    bit [1:0] __array;
    response_e m_response_status;
    initial begin
        __array = 2'b01;
        m_response_status = response_e'({ << bit { __array }});
    end
endmodule
```

### Affected_Files (C/C++)
[]