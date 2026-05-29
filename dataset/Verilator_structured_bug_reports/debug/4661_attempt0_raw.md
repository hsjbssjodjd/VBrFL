### Summary
FST/VCD waveform generation regression causes enum signals to lose their symbolic names and consolidates scopes under a single top-level, breaking GTKWave .gtkw files.

### Description
- Observed Behavior: 
  - In FST traces, enumerated signals no longer display their enum member names (e.g., show numeric values instead of IDLE/RUN/STOP).
  - Generated FST/VCD outputs now place all scopes under a single top-level container, which disrupts existing GTKWave .gtkw configurations.
- Verilog Feature: SystemVerilog enumerated types (typedef enum) and waveform dumping.
- Phase Analysis: VVP Runtime Execution

### Testcase (Verilog)
```verilog
module top;
    typedef enum logic [1:0] {IDLE, RUN, STOP} state_t;
    state_t state;

    initial begin
        $dumpfile("wave.fst");
        $dumpvars(0, top);
        state = IDLE;
        #10 state = RUN;
        #10 state = STOP;
        #10 $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]