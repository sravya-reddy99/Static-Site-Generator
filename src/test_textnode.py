import unittest
from textnode import TextNode, TextType, markdown_to_blocks, BlockType, block_to_block_type


class TestTextNode(unittest.TestCase):
    def test_eq1(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)

    def test_eq2(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.LINK)
        self.assertNotEqual(node, node2)

    def test_eq3(self):
        node = TextNode("This is a text node", TextType.BOLD,"google.com")
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertNotEqual(node, node2)

    def test_text(self):
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = node.text_node_to_html_node()
        self.assertEqual(html_node.tag, None)
        self.assertEqual(html_node.value, "This is a text node")
    
    def test_code_split(self):
        node = TextNode("This is `code` here", TextType.TEXT)
        self.assertEqual(
            node.split_nodes_delimiter([node], "`", TextType.CODE),
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("code", TextType.CODE),
                TextNode(" here", TextType.TEXT),
            ],
        )

    def test_bold_split(self):
        node = TextNode("a **b** c", TextType.TEXT)
        self.assertEqual(
            node.split_nodes_delimiter([node], "**", TextType.BOLD),
            [
                TextNode("a ", TextType.TEXT),
                TextNode("b", TextType.BOLD),
                TextNode(" c", TextType.TEXT),
            ],
        )

    def test_italic_split(self):
        node = TextNode("a _b_ c", TextType.TEXT)
        self.assertEqual(
            node.split_nodes_delimiter([node], "_", TextType.ITALIC),
            [
                TextNode("a ", TextType.TEXT),
                TextNode("b", TextType.ITALIC),
                TextNode(" c", TextType.TEXT),
            ],
        )

    def test_non_text_nodes_unchanged(self):
        node1 = TextNode("**bold**", TextType.BOLD)
        node2 = TextNode("text `code`", TextType.TEXT)
        node = TextNode("", TextType.TEXT)
        self.assertEqual(
            node.split_nodes_delimiter([node1, node2], "`", TextType.CODE),
            [
                node1,
                TextNode("text ", TextType.TEXT),
                TextNode("code", TextType.CODE),
            ],
        )

    def test_unmatched_delimiter_raises(self):
        node = TextNode("a **b c", TextType.TEXT)
        with self.assertRaises(ValueError):
            node.split_nodes_delimiter([node], "**", TextType.BOLD)

    def test_extract_markdown_images(self):
        node = TextNode("abc", TextType.TEXT)
        matches = node.extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_split_images(self):
        node = TextNode(
            "Text before ![img](https://example.com/img.png) text after",
            TextType.TEXT,
        )
        new_nodes = node.split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("Text before ", TextType.TEXT),
                TextNode("img", TextType.IMAGE, "https://example.com/img.png"),
                TextNode(" text after", TextType.TEXT),
            ],
            new_nodes,
        )


    def test_split_links(self):
        node = TextNode(
            "Go to [Boot.dev](https://www.boot.dev) now",
            TextType.TEXT,
        )
        new_nodes = node.split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("Go to ", TextType.TEXT),
                TextNode("Boot.dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" now", TextType.TEXT),
            ],
            new_nodes,
        )

    def test_text_to_textnodes_full(self):
        text = "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        node = TextNode(text, TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.TEXT),
                TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
                TextNode(" and a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
            node.text_to_textnodes(text),
        )

    def test_markdown_to_blocks(self):
        md = """
        This is **bolded** paragraph

        This is another paragraph with _italic_ text and `code` here
        This is the same paragraph on a new line

        - This is a list
        - with items
        """
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

def test_heading_block(self):
    block = "# Heading"
    self.assertEqual(block_to_block_type(block), BlockType.HEADING)


def test_paragraph_block(self):
    block = "This is a normal paragraph\nwith two lines."
    self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)


def test_code_block(self):
    block = "```\nprint('hello')\n```"
    self.assertEqual(block_to_block_type(block), BlockType.CODE)


def test_unordered_list_block(self):
    block = "- item one\n- item two"
    self.assertEqual(block_to_block_type(block), BlockType.UNORDERED_LIST)


def test_ordered_list_block(self):
    block = "1. first\n2. second\n3. third"
    self.assertEqual(block_to_block_type(block), BlockType.ORDERED_LIST)

if __name__ == "__main__":
    unittest.main()