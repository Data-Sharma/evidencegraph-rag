# EvidenceGraph operations

EvidenceGraph retains uploaded documents for local demonstration until the document is deleted. The default chunk size is 900 words with 120 words of overlap. If retrieval finds no matching passage, the API reports `unavailable` and abstains. A nonempty retrieval is `unassessed`; lexical overlap does not establish that the passages answer the question.

