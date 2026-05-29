### Summary
Verilator generates invalid C++ by casting std::string to QData when assigning to string fields in a struct, causing a C++ compile-time error.

### Description
1. Observed Behavior: During C++ compilation of Verilator-generated code, the compiler errors with “invalid cast from type ‘std::__cxx11::basic_string<char>’ to type ‘QData’” due to generated lines like (QData)(parts.at(0U)) where parts.at(0U) is a std::string. This occurs when constructing a struct with string fields using a SystemVerilog aggregate literal with named members.

2. Verilog Feature: SystemVerilog constructs involved include:
   - typedef struct with string members
   - Class method returning that struct
   - Queue of strings (string parts[$])
   - Aggregate struct literal assignment with named fields (e.g., '{positive: parts[0], negative: ""})

3. Phase Analysis: Elaboration (code generation). The parser succeeds, but the elaboration/code-generation phase produces incorrect C++ types that later fail during C++ compilation.

### Testcase (Verilog)
```verilog
package p;
  typedef struct {
    string positive;
    string negative;
  } parts_t;

  class F;
    function automatic parts_t get_parts(string raw);
      string parts[$];
      parts.push_back(raw);
      if (parts.size() == 1)
        return '{positive: parts[0], negative: ""};
      else
        return '{positive: parts[0], negative: parts[1]};
    endfunction
  endclass
endpackage

module issue_4921_tb;
  import p::*;
  initial begin
    F f = new();
    parts_t r = f.get_parts("abc-def");
  end
endmodule
/* begin begin begin begin */
```

### Affected_Files (C/C++)
["Vtestrunner__ALL.cpp", "Vtestrunner_svunit_pkg__03a__03afilter__Vclpkg__DepSet_h2ac5c5c3__0.cpp"]