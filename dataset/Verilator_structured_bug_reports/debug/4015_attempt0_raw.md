### Summary
Verilator rejects calling push_back on a dynamic queue that is a struct member, reporting it as an unsupported non-variable LHS.

### Description
- Observed Behavior: Compilation fails with the error: "Unsupported: Non-variable on LHS of built-in method 'push_back'" when invoking _foo.b.push_back(...) where b is a dynamic queue inside a struct. Using a temporary queue variable and then assigning it to the struct field avoids the error.
- Verilog Feature: SystemVerilog dynamic queue (int b[$]) as a field within a typedef struct, invoking the built-in queue method push_back on that struct member.
- Phase Analysis: Elaboration/semantic analysis phase during compilation (after parsing, before code generation), as the syntax parses but the tool flags the operation as unsupported.

### Testcase (Verilog)
```verilog
package p;
  typedef struct {
    int b[$];
  } foo_t;

  function automatic foo_t bar();
    foo_t _foo;
    _foo.b.push_back(1);
    return _foo;
  endfunction
endpackage
```

### Affected_Files (C/C++)
[]