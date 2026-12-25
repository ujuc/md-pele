Feature: Diagrams in the browser
  The page loads Pele from the CDN and Pele draws each diagram in place of its source.
  These scenarios need network access.

  Background:
    Given the extensions meta, fenced_code are also enabled

  Scenario: The pinned integrity hash matches the file on the CDN
    When the Pele script is downloaded from the default URL
    Then its SHA-384 hash is the pinned integrity value

  Scenario Outline: The official <type> examples are drawn as Pele draws them
    Given the official Pele examples of type "<type>"
    When the document is converted
    And the page is opened
    Then every diagram is identical to the one Pele draws from its source
    And the page reports no errors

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

  Scenario: Without the CDN every source stays readable
    Given the official Pele examples of type "flowchart"
    And the CDN is unreachable
    When the document is converted
    And the page is opened
    Then every diagram block still shows its source exactly as written
    And the page reports no errors

  Scenario: Without the CDN whitespace in a source is kept
    Given the Markdown text "```mermaid\n\n   A & B &amp; <b>  \n\n\n```"
    And the CDN is unreachable
    When the document is converted
    And the page is opened
    Then every diagram block still shows its source exactly as written
    And the page reports no errors

  Scenario: A custom URL draws the diagram without an integrity hash
    Given the Markdown document:
      """
      ```mermaid
      pie
       "a": 1
      ```
      """
    And Pele is loaded from the default URL with "?mirror" added
    When the document is converted
    And the page is opened
    Then the output does not contain "integrity"
    And the page shows 1 pie diagram

  Scenario Outline: Labels are drawn in <font> when the page asks for it
    Given the Markdown document:
      """
      ```mermaid
      flowchart LR
       A-->B
      ```
      """
    And the page stylesheet "<css>"
    When the document is converted
    And the page is opened
    Then the diagram labels use the font "<font>"

    Examples:
      | css                            | font    |
      | body { font-family: Verdana }  | Verdana |
      | :root { --pele-font: Georgia } | Georgia |

  Scenario: Code block styles do not reach the diagram
    Given the Markdown document:
      """
      ```mermaid
      flowchart LR
       A-->B
      ```
      """
    And the page stylesheet "pre { background: #272822; color: #f8f8f2; overflow: auto; padding: 16px }"
    When the document is converted
    And the page is opened
    Then the page shows 1 flowchart diagram
    And no diagram is inside a pre element

  Scenario: Two converted documents share a page
    Given the Markdown document:
      """
      ```mermaid
      flowchart LR
       accTitle: T
       A[첫째<br/>줄]-->B
      ```
      """
    When the document is converted
    And the page is opened with 2 copies of the converted document
    Then the page shows 2 flowchart diagrams
    And no element ID is used twice
    And the last diagram contains the text "첫째"

  Scenario: A syntax error is shown in place and the next diagram is still drawn
    The blank first line counts: the source reaches Pele exactly as written.

    Given the Markdown document:
      """
      ```mermaid

      flowchart LR
       A--[
      ```

      ```mermaid
      pie
       "a": 1
      ```
      """
    When the document is converted
    And the page is opened
    Then the first diagram block shows "Parse error on line 3"
    And the page shows 1 pie diagram

  Scenario: A script in a label does not run
    Given the Markdown document:
      """
      ```mermaid
      flowchart LR
       A["<script>window.hit = 1</script>x"]
      ```
      """
    When the document is converted
    And the page is opened
    Then the page shows 1 flowchart diagram
    And the script in the label has not run

  Scenario: The layout follows the width of the window
    Given a left-to-right flowchart of 9 nodes
    And a browser window 800 pixels wide
    When the document is converted
    And the page is opened
    Then the diagram is wider than it is tall
    And the diagram has 3 zoom buttons
    When the browser window becomes 360 pixels wide
    Then the diagram becomes taller than it is wide

  Scenario: Zoom can be turned off
    Given a left-to-right flowchart of 9 nodes
    And a browser window 800 pixels wide
    And the md_pele setting options is {"zoom": false}
    When the document is converted
    And the page is opened
    Then the page shows 1 flowchart diagram
    And the diagram has 0 zoom buttons
