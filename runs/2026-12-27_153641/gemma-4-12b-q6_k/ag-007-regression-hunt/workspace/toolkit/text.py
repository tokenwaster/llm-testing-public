def title_case(s: str) -> str:
    import re
    # We want to capitalize the first letter of each word, but 
    # we must be careful with apostrophes (e.g., "it's" -> "It's", 
    # not "It'S").
    # A good way to do this is to split by whitespace, capitalize each 
    # word, and join. However, "it's" should be "It's".
    # Actually, a simple regex to find words might work better.
    
    # The requirement from the test is: "it's a dog's life" -> "It's A Dog's Life"
    # .title() gives "It'S A Dog'S Life" because it treats the character 
    # after the apostrophe as a new word.
    
    def capitalize_word(word):
        if not word:
            return ""
        return word[0].upper() + word[1:].lower()

    # This is tricky because "it's" is one word but should be "It's" 
    # and "dog's" is one word but should be "Dog's".
    # The words are separated by spaces.
    words = s.split(' ')
    result = []
    for word in words:
        # We need to capitalize the first letter and lowercase the rest.
        # But we must preserve the apostrophe structure.
        # Wait, the test expects "It's A Dog's Life".
        # "it's" -> "It's"
        # "a" -> "A"
        # "dog's" -> "Dog's"
        # "life" -> "Life"
        # If we just lowercase the whole word and then capitalize the first letter:
        # "it's" -> "it's" -> "It's"
        # "dog's" -> "dog's" -> "Dog's"
        # This seems to work.
        res = word.lower()
        if res:
            res = res[0].upper() + res[1:]
        result.append(res)
    return " ".join(result)
