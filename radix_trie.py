class RadixNode:
    def __init__(self, prefix=""):
        self.prefix = prefix
        self.is_word = False
        self.meaning = ""
        self.children = {}  # Dict mapping first character of the edge to the child RadixNode

    def __repr__(self):
        return f"<RadixNode prefix='{self.prefix}' is_word={self.is_word}>"


class RadixTrie:
    def __init__(self):
        self.root = RadixNode()
        
    def _common_prefix_len(self, s1, s2):
        min_len = min(len(s1), len(s2))
        for i in range(min_len):
            if s1[i] != s2[i]:
                return i
        return min_len

    def insert(self, word, meaning):
        """
        Inserts a word and its meaning into the trie.
        Returns a list of strings representing the log of changes.
        """
        if not word:
            return ["Operation failed: Cannot insert an empty word."]

        logs = [f"[*] Attempting to insert '{word}' with meaning '{meaning}'"]
        node = self.root
        current_word = word
        
        while True:
            if not current_word:
                # Reached the exact node for the word
                if node.is_word:
                    logs.append(f"    - Word already exists. Updating meaning to '{meaning}'.")
                else:
                    logs.append("    - Marking existing node as complete word.")
                    node.is_word = True
                node.meaning = meaning
                return logs
                
            first_char = current_word[0]
            if first_char not in node.children:
                # Create a new branch
                new_node = RadixNode(current_word)
                new_node.is_word = True
                new_node.meaning = meaning
                node.children[first_char] = new_node
                logs.append(f"    - Created new edge with prefix '{current_word}'.")
                return logs
                
            child = node.children[first_char]
            common_len = self._common_prefix_len(current_word, child.prefix)
            
            if common_len == len(child.prefix):
                # The entire child prefix matches, move down
                logs.append(f"    - Matched full prefix '{child.prefix}'. Traversing down.")
                current_word = current_word[common_len:]
                node = child
            else:
                # Partial match, need to split the child node
                split_prefix = child.prefix[common_len:]
                logs.append(f"    - Partial match '{current_word[:common_len]}'. Splitting existing node '{child.prefix}' into '{child.prefix[:common_len]}' and '{split_prefix}'.")
                
                # The new mid-node which pushes down the original node's properties
                split_node = RadixNode(split_prefix)
                split_node.is_word = child.is_word
                split_node.meaning = child.meaning
                split_node.children = child.children
                
                # Convert the current child into just the common part
                child.prefix = child.prefix[:common_len]
                child.is_word = False
                child.meaning = ""
                # Point to the freshly pushed-down part
                child.children = {split_prefix[0]: split_node}
                
                # Now what if the inserted word extends beyond the common prefix?
                remaining_word = current_word[common_len:]
                if remaining_word:
                    logs.append(f"    - Adding remaining word part '{remaining_word}' as sibling branch.")
                    new_leaf = RadixNode(remaining_word)
                    new_leaf.is_word = True
                    new_leaf.meaning = meaning
                    child.children[remaining_word[0]] = new_leaf
                else:
                    logs.append("    - The inserted word ends exactly at the split point.")
                    child.is_word = True
                    child.meaning = meaning
                return logs

    def search(self, word):
        """
        Returns (meaning, log_list) if found, else (None, log_list)
        """
        if not word:
            return None, ["Cannot search empty word."]

        logs = [f"[*] Searching for '{word}'"]
        node = self.root
        current_word = word
        
        while current_word:
            first_char = current_word[0]
            if first_char not in node.children:
                logs.append(f"    - Edge starting with '{first_char}' not found. Word not in dictionary.")
                return None, logs
                
            child = node.children[first_char]
            
            if current_word.startswith(child.prefix):
                logs.append(f"    - Matched prefix '{child.prefix}'.")
                current_word = current_word[len(child.prefix):]
                node = child
            else:
                logs.append(f"    - Prefix mismatch on node '{child.prefix}'. Word not found.")
                return None, logs
                
        if node.is_word:
            logs.append(f"    - Word found! Meaning: '{node.meaning}'")
            return node.meaning, logs
        else:
            logs.append("    - Traversed successfully but the final node is not marked as a word.")
            return None, logs

    def delete(self, word):
        """
        Deletes a word. Returns a tuple (success_boolean, log_list).
        Also performs Radix Trie compression when nodes get orphaned.
        """
        if not word:
            return False, ["Cannot delete empty word."]

        logs = [f"[*] Attempting to delete '{word}'"]
        
        def _delete(current_node, parent_node, char_key, current_word):
            # Returns (is_deleted, logs)
            if not current_word:
                if not current_node.is_word:
                    return False, ["    - Word not found (not marked as a word)."]
                
                current_node.is_word = False
                current_node.meaning = ""
                return True, ["    - Removed word flag and meaning."]
                
            first_char = current_word[0]
            if first_char not in current_node.children:
                return False, [f"    - Branch '{first_char}' missing. Word not found."]
                
            child = current_node.children[first_char]
            if not current_word.startswith(child.prefix):
                return False, ["    - Prefix mismatch. Word not found."]
                
            remaining_word = current_word[len(child.prefix):]
            found, del_logs = _delete(child, current_node, first_char, remaining_word)
            
            if found:
                # Merge / Prune check returning to this node
                if not child.is_word and len(child.children) == 0:
                    # It's an empty leaf, prune it
                    del current_node.children[first_char]
                    del_logs.append(f"    - Pruned empty leaf node '{child.prefix}'.")
                elif not child.is_word and len(child.children) == 1:
                    # It has only one child, merge with the child
                    only_grandchild_key = list(child.children.keys())[0]
                    only_grandchild = child.children[only_grandchild_key]
                    merged_prefix = child.prefix + only_grandchild.prefix
                    del_logs.append(f"    - Merged node '{child.prefix}' with its unique child '{only_grandchild.prefix}' into '{merged_prefix}'.")
                    
                    only_grandchild.prefix = merged_prefix
                    # Connect directly from current_node to the newly merged grandchild
                    # We have to substitute the old first_char
                    del current_node.children[first_char]
                    current_node.children[merged_prefix[0]] = only_grandchild
            
            return found, del_logs
            
        found, operation_logs = _delete(self.root, None, None, word)
        logs.extend(operation_logs)
        if found:
            logs.append("    - Deletion completed successfully.")
        else:
            logs.append("    - Deletion failed.")
            
        return found, logs
