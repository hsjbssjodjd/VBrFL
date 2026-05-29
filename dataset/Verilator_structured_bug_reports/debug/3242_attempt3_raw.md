### Summary
Verilator incorrectly reports an UNUSED warning for a top-level wire that connects two submodules via inout ports (one drives, the other reads).

### Description
1. Observed Behavior: When lint warnings are enabled (e.g., with -Wall), Verilator emits a %Warning-UNUSED for a wire that connects two submodules through inout ports, even though the signal is functionally used (one submodule drives the inout and the other reads it). Without warnings, the design runs and produces the expected output (e.g., displaying 3737).
2. Verilog Feature: The issue involves inout ports on submodules, module instantiation, and a connecting wire/net.
3. Phase Analysis: The problem arises during the static lint analysis performed in the Elaboration phase (unused signal detection), not during Parsing or Runtime execution.

### Testcase (Verilog)
```verilog
module Sender #(parameter [31:0] outvalue = 32'd3737) (inout [31:0] OUT);
    assign OUT = outvalue;
endmodule

module Receiver (inout [31:0] IN);
    initial begin
        $display("%0d", IN);
        $finish;
    end
endmodule

module issue_3242_tb;
    wire [31:0] link;
    Receiver recv(.IN(link));
    Sender #(.outvalue(32'd3737)) send(.OUT(link));
endmodule
```

### Affected_Files (C/C++)
[]