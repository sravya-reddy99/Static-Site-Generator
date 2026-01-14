class HTMLNode:
    def __init__(self,tag=None,value=None,children=None,props=None):
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self):
        raise NotImplementedError
    
    def props_to_html(self):
        res = ""
        if self.props:
            for key in self.props:
                res+= f' {key}="{self.props[key]}"'
        return res
    
    def __repr__(self):
        return f"HTMLNode({self.tag},{self.value},{self.children},{self.props})"
    

class LeafNode(HTMLNode):
    def __init__(self,tag=None,value=None,props=None):
        super().__init__(tag,value,None,props)

    def to_html(self):
        if not self.value:
            raise ValueError("All leaf nodes must have a value.")
        elif not self.tag:
            return self.value
        else:
            return f'<{self.tag}{self.props_to_html()}>{self.value}</{self.tag}>'
        
class ParentNode(HTMLNode):
    def __init__(self,tag,children,props=None):
        super().__init__(tag,None,children,props)

    def to_html(self):
        if not self.tag:
            raise ValueError("Tag is Missing!!")
        elif not self.children:
            return ValueError("Must have children nodes")
        else:
            res = f'<{self.tag}{self.props_to_html()}>'
            for child in self.children:
                res += child.to_html()
            res += f'</{self.tag}>'
        return res
    
