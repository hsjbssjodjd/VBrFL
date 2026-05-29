### Summary
SystemVerilog string substr() returns an incorrect empty substring under specific class/static initialization context, causing wrong simulation results.

### Description
1. Observed Behavior: Calling s.substr(last_char_position+1, i) on the single-character string "*" (i.e., "*".substr(0, 0)) returns an empty string instead of "*", which triggers a fatal assertion: "Expected element to be *". This only occurs when a seemingly unrelated dash-comparison block remains in the loop; removing that block makes substr() return the correct value.
2. Verilog Feature: SystemVerilog string methods (substr, len), dynamic arrays of strings, class methods, static class members, $unit-scope static/const initialization, and character-to-string cast (string'(s[i])).
3. Phase Analysis: VVP Runtime Execution — the issue manifests as incorrect runtime evaluation of string operations during simulation, not parsing or elaboration.

### Testcase (Verilog)
```verilog
// SystemVerilog
class string_utils;
  typedef string array_of_string[];

  static function array_of_string split_by_dash(string s);
    string parts[$];
    int last_char_position = -1;

    for (int i = 0; i < s.len(); i++) begin
      if (i == s.len()-1) begin
        parts.push_back(s.substr(last_char_position+1, i));
      end
      // Removing this block makes substr() return "*" as expected
      if (string'(s[i]) == "-") begin
        parts.push_back(s.substr(last_char_position+1, i-1));
        last_char_position = i;
      end
    end

    return parts;
  endfunction
endclass

class filter;
  local static filter single_instance;

  static function filter get();
    if (single_instance == null)
      single_instance = new();
    return single_instance;
  endfunction

  local function new();
    string parts[] = string_utils::split_by_dash("*");
    if (parts.size() != 1)
      $fatal(0, "Expected single element");
    if (parts[0] != "*")
      $fatal(0, "Expected element to be *");
  endfunction
endclass

const filter _filter = filter::get();
```

### Affected_Files (C/C++)
[]