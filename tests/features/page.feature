Feature: The converted page
  The diagram source reaches the page unchanged, and Pele is loaded only where it is needed.

  Scenario: The diagram source is HTML-escaped
    Given the Markdown document:
      """
      ```mermaid
      graph LR
       A["x<br/>y &amp; </pre><script>alert(1)</script>"]
      ```
      """
    When the document is converted
    Then the output contains "x&lt;br/&gt;y &amp;amp; &lt;/pre&gt;"
    And the output does not contain "<br/>"
    And the output does not contain "alert(1)</script>"
    And the diagram source is:
      """
      graph LR
       A["x<br/>y &amp; </pre><script>alert(1)</script>"]
      """

  Scenario: A blank first line is kept
    An HTML parser drops one newline right after <pre>, so the block starts with a spare one.

    Given the Markdown document:
      """
      ```mermaid

      graph LR
      ```
      """
    When the document is converted
    Then the output contains:
      """
      <pre class="mermaid">

      graph LR
      </pre>
      """

  Scenario: Pele is loaded once for all diagrams
    Given the Markdown document:
      """
      ```mermaid
      a
      ```

      ```mermaid
      b
      ```
      """
    When the document is converted
    Then "<script src=" appears 1 time in the output
    And "pele.mount(" appears 1 time in the output
    And the output does not contain "<p>"

  Scenario: A document without diagrams loads nothing
    Given the extensions fenced_code are also enabled
    And the Markdown document:
      """
      # title

      ```python
      x
      ```
      """
    When the document is converted
    Then the output does not contain "<script"

  Scenario: One Markdown instance converts several documents
    Given a Markdown instance with md_pele
    When it converts a document with a diagram
    And after a reset it converts a document without one
    Then only the first output loads Pele

  Scenario: The usage example in the README works
    When the usage example in the README is run
    Then the diagram source is:
      """
      flowchart LR
        A[Mermaid text] --> B[SVG]
      """

  Scenario: Whitespace in a source is kept
    Given the Markdown text "```mermaid\n\n   A & B &amp; <b>  \n\n\n```"
    When the document is converted
    Then every diagram source is exactly as written

  Rule: The official Pele examples survive conversion

    Background:
      Given the extensions meta, fenced_code are also enabled

    Scenario: All official examples are present
      Given the official Pele example pages
      Then they hold 601 diagrams on 32 pages
      And the examples tables name every page

    Scenario Outline: The <type> sources reach the page exactly as written
      Given the official Pele examples of type "<type>"
      When the document is converted
      Then every diagram source is exactly as written

      Examples:
        | type          |
        | agentflow     |
        | architecture  |
        | block         |
        | c4            |
        | class         |
        | cynefin       |
        | er            |
        | eventmodeling |
        | flowchart     |
        | gantt         |
        | git           |
        | ishikawa      |
        | journey       |
        | kanban        |
        | mindmap       |
        | packet        |
        | pie           |
        | quadrant      |
        | radar         |
        | railroad      |
        | requirement   |
        | sankey        |
        | sequence      |
        | state         |
        | swimlane      |
        | timeline      |
        | treemap       |
        | treeview      |
        | usecase       |
        | venn          |
        | wardley       |
        | xychart       |
