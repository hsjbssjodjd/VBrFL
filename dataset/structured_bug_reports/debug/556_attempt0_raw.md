### Summary
Icarus Verilog vvp crashes (segmentation fault or assertion failure) when dynamically indexing a real unpacked array out of bounds.

### Description
- Observed Behavior:
  - Segmentation fault occurs during simulation when reading a real array element with a dynamically computed out-of-bounds index (e.g., index 3 into real [1:0]).
  - With index 2 (still out of bounds), vvp aborts with an assertion failure: array.cc:730: double __vpiArray::get_word_r(unsigned int): Assertion `vsig' failed.
  - Using a constant out-of-bounds index in the source produces an OOB warning at compile/elaboration time and does not crash.
  - Changing the array type from real to integer avoids the crash/assertion (no warnings/errors).
- Verilog Feature:
  - SystemVerilog unpacked array of real (real a[1:0]) with dynamic indexing via a packed vector (wire/reg).
- Phase Analysis:
  - VVP Runtime Execution (the crash/assertion occurs during simulation in the vvp runtime, not at parsing or elaboration).

### Testcase (Verilog)
```verilog
module top;
    real a[1:0];
    wire [7:0] idx = 3; // dynamic out-of-bounds index

    initial begin
        a[0] = 1.0;
        a[1] = 2.0;
        real r;
        r = a[idx]; // triggers OOB access to real array at runtime
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["array.cc"]