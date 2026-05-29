### Summary
Verilator incorrectly names directly nested generate blocks, causing hierarchical references to fail unless extra implicit genblk levels are included.

### Description
1. Observed Behavior: Hierarchical references from the testbench to internal memory arrays fail in Verilator with “can’t find it” errors unless the path includes multiple implicit genblk1 levels (e.g., mem_bank[bank].genblk1.genblk1.genblk1.dccm.dccm_bank.ram_core), whereas other simulators resolve the shorter, expected path (mem_bank[bank].dccm.dccm_bank.ram_core).
2. Verilog Feature: SystemVerilog generate constructs (if/for) with named and unnamed generate blocks, and hierarchical name resolution for module instances and arrays inside generate regions.
3. Phase Analysis: Elaboration. The issue arises during generate expansion and assignment of implicit names to unnamed generate blocks, affecting hierarchical name resolution after parsing.

### Testcase (Verilog)
```verilog
module ram_core;
    logic [7:0] mem [0:255];
endmodule

module dccm_container;
    genvar bank;
    generate
        for (bank = 0; bank < 1; bank = bank + 1) begin : mem_bank
            if (1) begin
                if (1) begin
                    if (1) begin : dccm
                        begin : dccm_bank
                            ram_core ram_core();
                        end
                    end
                end
            end
        end
    endgenerate
endmodule

module mem;
    generate
        if (1) begin : Gen_dccm_enable
            dccm_container dccm();
        end
    endgenerate
endmodule

module rvtop;
    mem mem();
endmodule

module tb_top;
`ifdef VERILATOR
`define DRAM(bank) rvtop.mem.Gen_dccm_enable.dccm.mem_bank[bank].genblk1.genblk1.genblk1.dccm.dccm_bank.ram_core.mem
`else
`define DRAM(bank) rvtop.mem.Gen_dccm_enable.dccm.mem_bank[bank].dccm.dccm_bank.ram_core.mem
`endif

    initial begin
        `DRAM(0)[0] = 8'hAA;
    end
endmodule
```

### Affected_Files (C/C++)
[]