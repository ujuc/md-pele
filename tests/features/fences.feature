Feature: Mermaid fences become diagram blocks
  A fenced block named mermaid becomes a <pre class="mermaid"> block that holds the diagram's source.
  A fence named plainly opens and closes where fenced_code says it does.

  Scenario Outline: A <fence> fence named <name> becomes a diagram block
    Given the Markdown document:
      """
      before
      <fence><name>
      graph LR

        A-->B
      <fence>
      after
      """
    When the document is converted
    Then the diagram source is:
      """
      graph LR

        A-->B
      """
    And the output contains "<p>before</p>"
    And the output contains "<p>after</p>"

    Examples:
      | fence | name    |
      | ```   | mermaid |
      | ```   | Mermaid |
      | ~~~   | mermaid |
      | ~~~   | Mermaid |
      | ````` | mermaid |
      | ````` | Mermaid |

  Scenario Outline: Spaces around the name of a <fence> fence are ignored
    Given the Markdown text "before\n<fence> mermaid  \ngraph LR\n\n  A-->B\n<fence>\nafter"
    When the document is converted
    Then the diagram source is:
      """
      graph LR

        A-->B
      """
    And the output contains "<p>before</p>"
    And the output contains "<p>after</p>"

    Examples:
      | fence |
      | ```   |
      | ~~~   |
      | ````` |

  Rule: A plain mermaid fence opens and closes where fenced_code says

    Background:
      Given the extensions fenced_code are also enabled

    Scenario: Adjacent diagrams
      Given the Markdown document:
        """
        ```mermaid
        A
        ```
        ```mermaid
        B
        ```
        """
      When the document is converted
      Then the page has 2 diagram blocks, as many as fenced_code finds mermaid blocks

    Scenario: A diagram between paragraphs without blank lines
      Given the Markdown document:
        """
        text
        ```mermaid
        A
        ```
        text
        """
      When the document is converted
      Then the page has 1 diagram block, as many as fenced_code finds mermaid blocks

    Scenario: An empty diagram
      Given the Markdown document:
        """
        ```mermaid
        ```
        """
      When the document is converted
      Then the page has 1 diagram block, as many as fenced_code finds mermaid blocks

    Scenario: Windows line endings
      Given the Markdown text "```mermaid\r\nA\r\n```\r\n"
      When the document is converted
      Then the page has 1 diagram block, as many as fenced_code finds mermaid blocks

    Scenario: Spaces after the closing fence
      Given the Markdown text "```mermaid\nA\n```  "
      When the document is converted
      Then the page has 1 diagram block, as many as fenced_code finds mermaid blocks

    Scenario: The name in capitals
      Given the Markdown document:
        """
        ```MERMAID
        A
        ```
        """
      When the document is converted
      Then the page has 0 diagram blocks, as many as fenced_code finds mermaid blocks

    Scenario: A fence inside an HTML comment
      Given the Markdown document:
        """
        <!--
        ```mermaid
        A
        ```
        -->
        """
      When the document is converted
      Then the page has 1 diagram block, as many as fenced_code finds mermaid blocks

    Scenario: A fence inside an HTML block
      Given the Markdown document:
        """
        <div>
        ```mermaid
        A
        ```
        </div>
        """
      When the document is converted
      Then the page has 1 diagram block, as many as fenced_code finds mermaid blocks

    Scenario: A closing fence longer than the opening one
      Given the Markdown document:
        """
        ```mermaid
        A
        `````
        """
      When the document is converted
      Then the page has 0 diagram blocks, as many as fenced_code finds mermaid blocks

    Scenario: A closing fence of the other kind
      Given the Markdown document:
        """
        ```mermaid
        A
        ~~~
        """
      When the document is converted
      Then the page has 0 diagram blocks, as many as fenced_code finds mermaid blocks

    Scenario: A fence that is never closed
      Given the Markdown document:
        """
        ```mermaid
        A
        """
      When the document is converted
      Then the page has 0 diagram blocks, as many as fenced_code finds mermaid blocks

    Scenario: More words after the name
      Given the Markdown document:
        """
        ```mermaid x
        A
        ```
        """
      When the document is converted
      Then the page has 0 diagram blocks, as many as fenced_code finds mermaid blocks

    Scenario: A mermaid line inside an open python fence
      Given the Markdown document:
        """
        ```python
        ```mermaid
        A
        ```
        """
      When the document is converted
      Then the page has 0 diagram blocks, as many as fenced_code finds mermaid blocks

    Scenario: A fence inside a list item
      Given the Markdown document:
        """
        - item

            ```mermaid
            A
            ```
        """
      When the document is converted
      Then the page has 0 diagram blocks, as many as fenced_code finds mermaid blocks

    Scenario: A fence inside a quote
      Given the Markdown document:
        """
        > ```mermaid
        > A
        > ```
        """
      When the document is converted
      Then the page has 0 diagram blocks, as many as fenced_code finds mermaid blocks

    Scenario: A fence indented by four spaces
      Given the Markdown text "    ```mermaid\n    A\n    ```"
      When the document is converted
      Then the page has 0 diagram blocks, as many as fenced_code finds mermaid blocks

  Rule: Other fences stay as they are

    Scenario Outline: A diagram quoted inside a longer fence stays code with <extensions>
      Given the extensions <extensions> are also enabled
      And the Markdown document:
        """
        ```python
        x = 1
        ```

        ````markdown
        ```mermaid
        graph LR
        ```
        ````
        """
      When the document is converted
      Then the output is the same as without md_pele

      Examples:
        | extensions              |
        | fenced_code             |
        | fenced_code, codehilite |
        | extra                   |

    Scenario: A diagram quoted inside a longer fence stays code without other extensions
      Given the Markdown document:
        """
        ```python
        x = 1
        ```

        ````markdown
        ```mermaid
        graph LR
        ```
        ````
        """
      When the document is converted
      Then the output is the same as without md_pele

    Scenario Outline: A fence opened with <opening> is left to fenced_code
      fenced_code would call these mermaid too, but md_pele converts only the plain name.

      Given the extensions fenced_code are also enabled
      And the Markdown document:
        """
        ```<opening>
        A
        ```
        """
      When the document is converted
      Then the output is the same as without md_pele

      Examples:
        | opening              |
        | {.mermaid}           |
        | mermaid hl_lines="1" |

    Scenario: An unclosed mermaid fence is left to Markdown
      Given the Markdown document:
        """
        ```mermaid
        graph LR
        """
      When the document is converted
      Then the output is the same as without md_pele

  Rule: What comes before a diagram does not swallow it

    Background:
      Given the extensions fenced_code, attr_list are also enabled

    Scenario: A code block whose attributes contain backticks
      Given the Markdown document:
        """
        ```{.python title="`x`"}
        x
        ```

        ```mermaid
        A
        ```

        ~~~~~
        """
      When the document is converted
      Then the diagram source is:
        """
        A
        """

    Scenario: A line of tildes longer than a later one
      Given the Markdown document:
        """
        Title
        ~~~~~~~~~~~~

        ```mermaid
        A
        ```

        ~~~~~
        """
      When the document is converted
      Then the diagram source is:
        """
        A
        """

    Scenario: A tilde fence closed only by a shorter line
      Given the Markdown document:
        """
        ~~~~~~
        not closed by
        ~~~

        ```mermaid
        A
        ```

        ~~~~~
        """
      When the document is converted
      Then the diagram source is:
        """
        A
        """
