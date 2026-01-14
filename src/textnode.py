from enum import Enum
from htmlnode import LeafNode
import re
import textwrap

class TextType(Enum):
    TEXT = "text"
    BOLD = "bold"
    ITALIC = "italic"
    CODE = "code"
    LINK = "link"
    IMAGE = "image"

class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"

class TextNode:
    def __init__(self,text,text_type,url=None):
        self.text = text
        self.text_type = text_type
        self.url = url

    def __eq__(self,other):
        return self.text == other.text and self.text_type == other.text_type and self.url == other.url
    
    def __repr__(self):
        return f"TextNode({self.text},{self.text_type.value},{self.url})"
    
    def text_node_to_html_node(self):
        if self.text_type == TextType.TEXT:
            return LeafNode(None,self.text)
        elif self.text_type == TextType.BOLD:
            return LeafNode("b",self.text)
        elif self.text_type == TextType.ITALIC:
            return LeafNode("i",self.text)
        elif self.text_type == TextType.CODE:
            return LeafNode("code",self.text)
        elif self.text_type == TextType.LINK:
            return LeafNode("a",self.text,{"href": self.url})
        elif self.text_type == TextType.IMAGE:
            return LeafNode("img","",{"src": self.url, "alt": self.text})
        else:
            raise Exception("TextType is invalid")
        
    def split_nodes_delimiter(self, old_nodes, delimiter, text_type):
        res_nodes = []
        for node in old_nodes:
            if node.text_type != TextType.TEXT:
                res_nodes.append(node)
            else:
                nodes_list = node.text.split(delimiter)
                if len(nodes_list) % 2 == 0:
                    raise ValueError("Invalid markdown: unmatched delimiter")
                for i,text in enumerate(nodes_list):
                    if text == "":
                        continue
                    if i % 2 == 0:
                        new_node = TextNode(text,TextType.TEXT)
                    else:
                        new_node = TextNode(text,text_type)
                    res_nodes.append(new_node)
        return res_nodes
    
    def extract_markdown_images(self,text):
        alt_list = re.findall(r"\!\[(.*?)\]",text)
        url_list = re.findall(r"\((.*?)\)",text)
        res = []
        for i,ele in enumerate(alt_list):
            res.append((ele,url_list[i]))
        return res
    
    def extract_markdown_links(self,text):
        alt_list = re.findall(r"\[(.*?)\]",text)
        url_list = re.findall(r"\((.*?)\)",text)
        res = []
        for i,ele in enumerate(alt_list):
            res.append((ele,url_list[i]))
        return res
    
    def split_nodes_image(self, old_nodes):
        res_nodes = []
        for node in old_nodes:
            if node.text_type != TextType.TEXT:
                res_nodes.append(node)
            else:
                text = node.text
                images = self.extract_markdown_images(text)
                if len(images) == 0:
                    res_nodes.append(node)
                    continue

                for alt,url in images:
                    markdown = f"![{alt}]({url})"
                    parts = text.split(markdown,1)
                    if len(parts) != 2:
                        raise ValueError("Invalid markdown: image syntax error")
                    before, after = parts
                    if before != "":
                        res_nodes.append(TextNode(before,TextType.TEXT))
                    res_nodes.append(TextNode(alt,TextType.IMAGE,url))
                    text = after
                if text != "":
                    res_nodes.append(TextNode(text, TextType.TEXT))                 
        return res_nodes
    

    def split_nodes_link(self, old_nodes):
        res_nodes = []
        for node in old_nodes:
            if node.text_type != TextType.TEXT:
                res_nodes.append(node)
            else:
                text = node.text
                links = self.extract_markdown_links(text)
                if len(links) == 0:
                    res_nodes.append(node)
                    continue

                for alt,url in links:
                    markdown = f"[{alt}]({url})"
                    parts = text.split(markdown,1)
                    if len(parts) != 2:
                        raise ValueError("Invalid markdown: link syntax error")
                    before, after = parts
                    if before != "":
                        res_nodes.append(TextNode(before,TextType.TEXT))
                    res_nodes.append(TextNode(alt,TextType.LINK,url))
                    text = after
                if text != "":
                    res_nodes.append(TextNode(text, TextType.TEXT))                 
        return res_nodes
    
    def text_to_textnodes(self,text):
        nodes = [TextNode(text, TextType.TEXT)]

        nodes = self.split_nodes_image(nodes)
        nodes = self.split_nodes_link(nodes)

        nodes = self.split_nodes_delimiter(nodes, "`", TextType.CODE)
        nodes = self.split_nodes_delimiter(nodes, "**", TextType.BOLD)
        nodes = self.split_nodes_delimiter(nodes, "_", TextType.ITALIC)

        return nodes
    
def markdown_to_blocks(markdown):
    markdown = textwrap.dedent(markdown)
    blocks = markdown.split("\n\n")
    ans_blocks = []
    for block in blocks:
        b = block.strip()
        if b != "":
            ans_blocks.append(b)
    return ans_blocks

def block_to_block_type(block):
    if re.match(r"^#{1,6}",block):
        return BlockType.HEADING
    elif block.startswith("```\n") and block.endswith("```"):
        return BlockType.CODE
    
    lines = block.split("\n")
    if all(line.startswith("> ") for line in lines):
        return BlockType.QUOTE
    elif all(line.startswith("- ") for line in lines):
        return BlockType.UNORDERED_LIST
    
    isOrdered = True
    for i,line in enumerate(lines):
        if not line.startwith(f"{i+1}. "):
            isOrdered = False
            break
    if isOrdered and len(lines) > 0:
        return BlockType.ORDERED_LIST
    return BlockType.PARAGRAPH