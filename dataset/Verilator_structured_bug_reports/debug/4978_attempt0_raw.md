### Summary
Verilator generates incorrect code for struct member assignments by failing to truncate to the declared field width, causing incorrect simulation values.

### Description
1. Observed Behavior:
- Assigning to a SystemVerilog struct field declared as logic [4:0] from r_id[4:0] results in ts.id = 42 instead of the expected 10 (lower 5 bits of 42).
- The error appears when using a struct aggregate assignment (e.g., ts = '{id: ...}) and/or a ternary expression with a sized literal (5'b0) in the branch; the generated C++ lacks a 5-bit mask (0x1f), so values are not truncated to the field width.
- When the ternary uses an unsized 0 instead of 5'b0, Verilator emits proper masking (0x1fU & r_id) and the result is correct.

2. Verilog Feature:
- SystemVerilog typedef struct with packed field widths and aggregate struct literal assignment with named members.
- Bit slicing (r_id[4:0]) and conditional operator (?:) with a sized literal (5'b0) versus unsized 0, affecting width propagation and truncation.

3. Phase Analysis:
- Elaboration: Width inference and code generation incorrectly omit truncation (masking) to the declared struct field width in the emitted C++, leading to wrong simulation behavior. This is not a parsing issue, and the discrepancy is visible directly in the generated C++ (codegen/elaboration), not a runtime backend problem.

4. You do not need to include reproduction steps.

### Testcase (Verilog)
```verilog
module top;
    typedef struct {
        logic [4:0] id;
    } TestStruct;

    reg en;
    reg [7:0] r_id;
    TestStruct ts;

    assign ts = '{id: en ? r_id[4:0] : 5'b0};

    initial begin
        en = 1'b1;
        r_id = 8'd42;
        #1;
        $display("ts.id = %0d", ts.id);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]