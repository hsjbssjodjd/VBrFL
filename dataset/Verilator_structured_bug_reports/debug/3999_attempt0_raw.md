### Summary
Verilator crashes with a segmentation fault when a SystemVerilog enum’s .next method is used inside a function that is evaluated in a localparam (constant expression).

### Description
1. Observed Behavior:
- Compiling the code causes a segmentation fault. Under gdb, the crash occurs at V3LinkDot.cpp:1256 due to a null dereference: nodep->getChildDTypep() is null in a path involving a node named "__Venumtab_enum_next0".
- The failure is triggered when a function returning enm.next is used to initialize a localparam.

2. Verilog Feature:
- SystemVerilog enumerated types and the enum iterator method .next.
- Use of functions in constant expressions (localparam initialization), i.e., constant/const-evaluable functions.

3. Phase Analysis:
- Elaboration/linking/constant folding stage during compilation (not parsing or runtime). Specifically, the LinkDot visitor handling the dotted enum method (.next) on a value being const-evaluated for a parameter.

### Testcase (Verilog)
```verilog
module t;
  typedef enum logic {E0, E1} enm_t;

  function automatic enm_t get2();
    enm_t enm = E0;
    return enm.next;
  endfunction

  localparam enm_t ENUM_SECOND = get2();
endmodule
```

### Affected_Files (C/C++)
["V3LinkDot.cpp"]