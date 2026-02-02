from bs4 import BeautifulSoup as bs
from bs4 import Comment


def amplify(html_string, twitter_code=False):
    if html_string is None or "":
        return ""
    canonical_link = '<link rel="canonical" href="https://medicine.careers360.com/manifest.json">'
    amp_biolerplate = "<style amp-boilerplate>body{-webkit-animation:-amp-start 8s steps(1,end) 0s 1 normal both;-moz-animation:-amp-start 8s steps(1,end) 0s 1 normal both;-ms-animation:-amp-start 8s steps(1,end) 0s 1 normal both;animation:-amp-start 8s steps(1,end) 0s 1 normal both}@-webkit-keyframes -amp-start{from{visibility:hidden}to{visibility:visible}}@-moz-keyframes -amp-start{from{visibility:hidden}to{visibility:visible}}@-ms-keyframes -amp-start{from{visibility:hidden}to{visibility:visible}}@-o-keyframes -amp-start{from{visibility:hidden}to{visibility:visible}}@keyframes -amp-start{from{visibility:hidden}to{visibility:visible}}</style><noscript><style amp-boilerplate>body{-webkit-animation:none;-moz-animation:none;-ms-animation:none;animation:none}</style></noscript>"
    amp_iframe = '<script async custom-element="amp-iframe" src="https://cdn.ampproject.org/v0/amp-iframe-0.1.js"></script>'
    soup = bs(html_string, "html.parser")
    INVALID_ATTRS = [
        "lang",
        "language",
        "onmouseover",
        "onmouseout",
        "script",
        "style",
        "font",
        "dir",
        "face",
        "hspace",
        "border",
        "valign",
        "align",
        "vlink",
        "alink",
        "cellpadding",
        "cellspacing",
        "name",
        "contenteditable",
        "draggable",
        "spellcheck",
        "egu_id",
        "action_location",
        "type",
        "nowrap",
        "vspace",
        "hspace",
        "color",
        "size",
        "usemap",
        "coords",
        "shape",
        "rules",
        "_fcksavedurl",
        "pubdate",
        "height",
        "clear",
        "data-ved",
        "ping",
    ]

    INVALID_TAGS = [
        "font",
        "map",
        "area",
        "param",
        "o:smarttagtype",
        "xml",
        "w:worddocument",
        "w:view",
        "w:latentstyles",
        "w:browserlevel",
        "meta",
        "esi:include",
    ]

    # Remove Comments
    comments = soup.find_all(string=lambda text: isinstance(text, Comment))
    for el in comments:
        el.extract()

    # Remove styles
    for tag in soup():
        if tag.name in INVALID_TAGS:
            tag.name = "span"
            tag.attrs = {}
        for attribute in INVALID_ATTRS:
            if (
                attribute == "height"
                and tag.name == "img"
                or tag.name == "amp-img"
            ):
                pass
            else:
                del tag[attribute]

    for el in soup.find_all(
        [
            "a",
            "img",
            "iframe",
            "script",
            "style",
            "html",
            "head",
            "div",
            "p",
            "col",
            "object",
            "table",
            "blockquote",
        ]
    ):
        # Remove onClick
        if el.get("onclick"):
            el.extract()

        if el.get("style") and "important" in el.get("style"):
            del el["style"]

        # for head tag
        if el.name == "head":
            el.extract()

        # for anchor tag
        if el.name == "a":
            if el.get("href") and el.get("href").startswith("javascript"):
                # href starts with javascript is ot allowed
                del el["href"]
            if el.get("target"):
                if el.get("target").startswith("popup"):
                    del el["target"]
                else:
                    el["target"] = "_blank"
            if el.get("href") and "infogram" in el.get("href"):
                el.extract()

            # Remove mobile_app_target attribute from a tag
            if el.get("mobile_app_target"):
                del el["mobile_app_target"]

            # Remove jsaction attribute from a tag
            if el.get("jsaction"):
                del el["jsaction"]

            # Replace spcae with empty string
            if el.get("href"):
                el["href"] = el["href"].replace("%20", " ")

        # for image tag
        elif el.name == "img":
            if el.get("src") and el.get("src").startswith("javascript"):
                del el["src"]
            el.name = "amp-img"
            # img-amp layout, width & height important
            el["layout"] = "responsive"
            if el.get("width") is None or el.get("height") is None:
                el["width"] = "1"
                el["height"] = "1"

            
        # for -iframe
        elif el.name == "iframe" or el.name == "object":
            if ".pdf" in el.get("src", "") or ".pdf" in el.get("data", ""):
                el.replaceWith(bs(el.encode_contents(), "html.parser"))

            else:
                # adding script file for amp-iframe
                # if soup.head is not None:
                # soup.head.append(bs(amp_iframe, 'html.parser'))
                if el.get("src") and el.get("src").startswith("javascript"):
                    del el["src"]
                # layout,frameborder,sandox,width & height are important
                if el.get("data"):
                    el["src"] = el["data"]
                    del el["data"]
                if el.get("type"):
                    del el["type"]
                if el.get("allowtransparency"):
                    del el["allowtransparency"]
                if el.get("marginheight"):
                    del el["marginheight"]
                if el.get("marginwidth"):
                    del el["marginwidth"]
                if el.get("allowfullscreen"):
                    del el["allowfullscreen"]
                if el.get("mozallowfullscreen"):
                    del el["mozallowfullscreen"]
                if el.get("webkitallowfullscreen"):
                    del el["webkitallowfullscreen"]

                el.name = "amp-iframe"
                el["layout"] = "responsive"
                el["frameborder"] = "0"
                el["sandbox"] = "allow-scripts allow-same-origin"

                if el.get("width"):
                    el["width"] = el["width"].rstrip("%")
                else:
                    el["width"] = "100"
                if el.get("height"):
                    el["height"] = el["height"].rstrip("%")
                else:
                    el["height"] = "100"

        # for -script
        elif el.name == "script" or el.name == "style":
            # Remove Tag
            el.extract()

        elif el.name == "div":
            if el.get("class") and "infogram-embed" in el.get("class"):
                el.extract()

        elif el.name == "col":
            if el.get("width"):
                del el["width"]

            elif el.get("height"):
                del el["height"]

            else:
                pass

        elif el.name == "table":
            if el.get("background"):
                del el["background"]
            if el.get("bordercolor"):
                del el["bordercolor"]

        elif el.name == "ul":
            if el.get("type"):
                del el["type"]

        if twitter_code:
            if el.name == "blockquote":
                twitter_soup = bs(el.encode_contents(), "html.parser")
                for twel in twitter_soup.find_all("a"):
                    s_url = twel.get("href", "")
                    domain_url = s_url.split("//")[-1].split("/")
                    if len(domain_url) > 3 and "status" in domain_url:
                        el.name = "amp-twitter"
                        el["layout"] = "responsive"
                        el["width"] = "375"
                        el["height"] = "497"
                        el["data-tweetid"] = domain_url[3].split("?")[0]
                        el.string = ""

    try:
        data = soup.decode("UTF-8").replace("<html", "<html amp")
    except RecursionError:
        data = html_string.replace("<html", "<html amp")
    soup = None
    return data
