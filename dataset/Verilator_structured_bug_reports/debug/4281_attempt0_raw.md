### Summary
Verilator crashes with a segmentation fault during AST processing when handling class-scoped typedefs in a parameterized SystemVerilog class inside a package, triggered by class scope resolution (e.g., C::a_ch_t and C#()::Get).

### Description
- Observed Behavior: Verilator terminates with SIGSEGV at AstNode::privateAs<AstNodeDType, AstNode*> (nodep=0x1) in V3Ast.h:2073, called via AstTypedef::childDTypep during AST dump/check. The backtrace shows the crash occurs inside BrokenCheckVisitor::processEnter while dumping/checking the AST in the “param” stage (V3Param::param), indicating an internal AST inconsistency (a dtype pointer set to an invalid sentinel 0x1).
- Verilog Feature: SystemVerilog packages and parameterized classes with class-scoped typedefs (enums and packed structs), cross-package parameter references (param_pkg::AW), and external class scope resolution including parameterless specialization (C::a_ch_t, C#()::Get) and enum type casts (C::d_op_t'(...)).
- Phase Analysis: Elaboration/Parameterization phase (post-parsing AST processing). The crash occurs during V3Param::param combined with BrokenCheckVisitor in V3Broken.cpp while dumpCheckGlobalTree is active, not at parsing or runtime.

### Testcase (Verilog)
```verilog
package param_pkg;
  localparam int AW = 16;
endpackage

package pkg;
  class C #(parameter AW = param_pkg::AW);
    typedef enum logic [2:0] { Get = 3'h4 } a_op_t;
    typedef struct packed {
      logic                      valid;
      a_op_t                     opcode;
      logic [param_pkg::AW-1:0]  address;
    } a_ch_t;
  endclass
endpackage

import param_pkg::*;
import pkg::*;

module top(input logic clk);
  C::a_ch_t a_channel;
  logic a_read;

  assign a_read = (a_channel.opcode == C#()::Get);
endmodule
```

### Affected_Files (C/C++)
["../V3Ast.h", "../V3AstNodeOther.h", "../V3AstNodes.cpp", "../V3Ast.cpp", "../V3Error.h", "../V3Broken.cpp", "./V3Ast__gen_visitor_defns.h", "../V3AstNodeDType.h", "../V3Global.h", "/usr/include/c++/8/bits/basic_string.h", "../Verilator.cpp"]