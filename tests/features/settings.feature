Feature: Settings
  The site's configuration chooses where Pele comes from and which options pele.mount() gets.

  Background:
    Given the Markdown document:
      """
      ```mermaid
      a
      ```
      """

  Scenario: By default Pele comes from jsDelivr, pinned and checked
    When the document is converted
    Then the script URL names the pinned Pele version
    And the script carries the pinned integrity hash

  Scenario: A custom URL is escaped and carries no integrity hash
    Given the md_pele setting url is "/js/pele.js?a=1&b=\""
    When the document is converted
    Then the output contains:
      """
      src="/js/pele.js?a=1&amp;b=&quot;"
      """
    And the output does not contain "integrity"

  Scenario: Options reach pele.mount() and cannot close the script
    Given the md_pele setting options is {"zoom": false, "fontFamily": "</script>"}
    When the document is converted
    Then the output contains:
      """
      {"zoom": false, "fontFamily": "\u003c/script>"}
      """
    And "</script>" appears 2 times in the output

  Scenario: Empty options mean the defaults
    A settings file with "options:" and no value gives null.

    Given the md_pele setting options is null
    When the document is converted
    Then the output contains "pre.textContent, {});"

  Scenario: Options that JSON cannot carry are refused
    Given the md_pele options hold a Python function
    Then converting the document raises a TypeError

  Scenario: The extension can be passed as an object
    When the document is converted by a PeleExtension object with the options {"zoom": false}
    Then the output contains:
      """
      {"zoom": false}
      """
