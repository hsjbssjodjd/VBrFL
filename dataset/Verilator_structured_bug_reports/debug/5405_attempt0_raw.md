### Summary
Waveform tracing shows extra/incorrect transitions for SystemVerilog event variables, even though event synchronization behaves correctly at runtime.

### Description
1. Observed Behavior:
   - When viewing a named event (declared with the event type) in GTKWave, the waveform appears incorrect, showing extra or misleading transitions.
   - Despite the incorrect trace, runtime behavior is correct: triggering the event with ->Ev_Test correctly releases processes waiting on @(Ev_Test).

2. Verilog Feature:
   - SystemVerilog named events:
     - Declaration: event Ev_Test;
     - Trigger: ->Ev_Test;
     - Event control: @(Ev_Test)

3. Phase Analysis:
   - VVP Runtime Execution: The bug most likely occurs during simulation trace generation/output (e.g., VCD/FST), not during parsing or elaboration, since synchronization semantics are correct but the waveform display is wrong.

4. Additional Context:
   - Reported on Verilator 5.029 devel (rev v5.028-10-ga9635aaa2).

### Testcase (Verilog)
```verilog
module top;
    event Ev_Test;

    initial begin
        #1  -> Ev_Test;
        #9  -> Ev_Test;
        #10 -> Ev_Test;
        #20 $finish;
    end

    // Confirms runtime semantics are correct (wait releases at each trigger)
    initial begin
        forever begin
            @(Ev_Test);
            $display("Ev_Test triggered at time %0t", $time);
        end
    end
endmodule
```

### Affected_Files (C/C++)
[]