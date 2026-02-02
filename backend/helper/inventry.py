from bs4 import BeautifulSoup
import cssutils

def insert_inventory(story, live_blog):
    soup = BeautifulSoup(story, "html.parser")
    soup = remove_height_width_from_html_content(soup=soup)
    p_tags = soup.find_all("p", recursive=True)
    non_table_p_tags = [
        p_tag for p_tag in p_tags if not p_tag.find_parents("table")
    ]
    if len(non_table_p_tags) >= 3:
        for i in range(3):
            tag = soup.new_tag("div", attrs={"class": "inventory"})
            non_table_p_tags[i].insert_after(tag)

    return soup

def remove_height_width_from_html_content(soup):
    if soup:
        # Remove width and height attributes from all tags
        for tag in soup.find_all(True):  # True finds all tags
            if tag.name == 'amp-img' or tag.name == 'img':
                continue
            if 'width' in tag.attrs:
                del tag.attrs['width']
            if 'height' in tag.attrs:
                del tag.attrs['height']

            # Remove width and height from style attribute if it exists
            if 'style' in tag.attrs:
                style = cssutils.parseStyle(tag['style'])
                if 'width' in style:
                    style.removeProperty('width')
                if 'height' in style:
                    style.removeProperty('height')
                # Update the tag's style attribute
                tag['style'] = style.cssText
    return soup

def insert_polls_block(story, target_index = 3, limit = 200):
    """
    Inserts the polls block dev class
    after the 3rd <p> tag in the story for the news.
    """
    
    soup = BeautifulSoup(story, "html.parser")

    total_chars = 0
    insert_after_p = None

    # check all <p> tags
    for p in soup.find_all("p"):
        # Skip table
        if p.find_parent("table"):
            continue  

        # Count paragraph characters
        text = p.get_text(strip=True)
        total_chars += len(text)

        # if limit reached, mark <p> for insertion
        if total_chars >= limit:
            insert_after_p = p
            break

    # insertion point found
    if insert_after_p:
        poll_div = soup.new_tag("div", attrs={"class": "polls-inventory-block", "id": "polls-inventory-block"})
        insert_after_p.insert_after(poll_div)

    return str(soup)