### Summary
Icarus Verilog 11.0 triggers an internal elaboration error when a SystemVerilog function assigns the result of a bit-vector left shift to a dynamic array and performs arithmetic with it.

### Description
- Observed Behavior: The compiler emits internal errors like “I do not know how to elaborate (ivl_type_t) this expression.” on expressions such as (bit8_lsb1 << axsize) and ByteCount - unaligned_byte_shift, with reported expression types 8PEBShift and 8PEBinary.
- Verilog Feature: SystemVerilog constructs including 2-state bit types (bit), dynamic arrays (typedef bit [7:0] byte_da_t[]), and the shift and binary operators used within a function.
- Phase Analysis: Elaboration. The error message explicitly states a failure to elaborate expressions, indicating the issue occurs during the elaboration phase rather than parsing or runtime.

### Testcase (Verilog)
```verilog
module top;
  typedef bit [7:0] byte_da_t[];

  function automatic byte_da_t ByteCount(input int axsize);
    byte_da_t ByteCount;
    bit [7:0] bit8_lsb1 = 8'b00000001;
    integer unaligned_byte_shift;
    begin
      // Left shift of a bit-vector assigned to a dynamic array (triggers internal error)
      ByteCount = (bit8_lsb1 << axsize);
      // Binary arithmetic mixing dynamic array and integer (also triggers internal error)
      unaligned_byte_shift = 3;
      ByteCount = ByteCount - unaligned_byte_shift;
    end
  endfunction
endmodule
```

### Affected_Files (C/C++)
[]