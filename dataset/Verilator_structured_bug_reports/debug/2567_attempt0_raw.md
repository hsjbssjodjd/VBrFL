### Summary
Compilation error occurs when a class member is a typedef of a packed struct with an unpacked array and the element width parameter WDT is 5 or greater.

### Description
- Observed Behavior: The compiler fails during compilation when WDT is set to 5 or higher; the same construct compiles successfully when WDT is 4 or lower. A log file was referenced but not included in the report.
- Verilog Feature: SystemVerilog typedef of a packed struct with an unpacked array dimension, used as a class member (class property).
- Phase Analysis: Elaboration phase. Parsing is unlikely the cause because the syntax is accepted for smaller widths; the failure appears related to type sizing or width computation during elaboration.

### Testcase (Verilog)
```verilog
module t;

    localparam WDT = 5; // WDT >= 5 fails; WDT <= 4 passes

    typedef struct packed {
        logic [WDT-1:0] data;
    } [15:0] w_t;

    class WrReqQ;
        w_t w;
    endclass

endmodule
```

### Affected_Files (C/C++)
[]