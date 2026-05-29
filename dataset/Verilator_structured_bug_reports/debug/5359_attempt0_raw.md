### Summary
Verilator emits an internal error “Node has no type” when compiling a SystemVerilog class that allocates an object with “new” and calls randomize() inside a static function.

### Description
1. Observed Behavior: During compilation, Verilator first reports “new() not expected in this context” at the assignment of a class handle using "new", followed by an internal error “Node has no type” originating from V3Width.cpp:6979, causing compilation to fail.
2. Verilog Feature: SystemVerilog class handle allocation using the "new" expression (default constructor) and invoking the built-in randomize() method within a static class function; assignment of the "new" expression to a class-typed variable.
3. Phase Analysis: The internal error arises during RTL Optimization/type-width analysis (V3Width pass), i.e., after parsing and initial elaboration, in Verilator’s width/type propagation stage.

### Testcase (Verilog)
```verilog
class txn_type_t;
    rand bit a;

    static function txn_type_t generate_txn();
        txn_type_t txn = new;
        bit success = txn.randomize();
        assert(success);
        return txn;
    endfunction
endclass

module top;
    initial begin
        txn_type_t t = txn_type_t::generate_txn();
    end
endmodule
```

### Affected_Files (C/C++)
["../V3Width.cpp"]