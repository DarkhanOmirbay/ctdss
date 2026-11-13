# Lecture 3 — Knowledge Representation and Cognitive Architectures

## Sources and coverage

- `Лекция_3_Knowledge Representation.pptx`: all 43 slides, including image-only definitions, code, inheritance diagrams, and rules. Notes contain numeric placeholders rather than extra instruction.
- `Lecture 3_Knowledge Representation.ipynb`: all 30 cells (zero-based 0–29), stored outputs and the saved semantic-network plot. Full source code is reproduced below.
- Root course syllabus: Week 3, symbolic/distributed knowledge and cognitive architecture learning outcomes. The root PDF is the scanned syllabus, not a supplied textbook.
- No separate self-check document is supplied. Revision questions below are supplementary.

## 1. Data, information, and knowledge (slides 1–9)

**Data** are recorded values or observations without sufficient interpretation. **Information** adds context: what a value describes, its units, and its role. **Knowledge** expresses useful relationships, regularities, rules, and concepts that support interpretation and decisions.

| Level | Lecture example |
|---|---|
| Data | `38.5`, `120`, `75` |
| Information | Temperature 38.5°C, heart rate 120 bpm, age 75 years |
| Knowledge | An explicit rule relating a temperature condition to a fever label; combined observations may suggest an abnormal condition |

These medical examples illustrate representation and are not validated diagnostic instructions. The processing diagram is raw data → information → knowledge → knowledge base → model → decision. An architecture may combine these stages rather than literally convert all knowledge through one linear pipeline.

**Knowledge representation (KR)** is the formal organization of knowledge into structures a program can store, query, and use. A **representation model** supplies the language or schema for doing this. It allows expert systems, search systems, and intelligent applications to derive conclusions beyond merely storing isolated values.

## 2. Eight representation approaches (slides 7–38)

| Approach | What is represented | Example | Main tradeoff |
|---|---|---|---|
| Logical models | Facts and formal relations | `Student(Anna)` | Precise inference; formalization is demanding |
| Production rules | Conditions and conclusions/actions | IF overheating AND vibration THEN high failure risk | Explainable; rule maintenance can grow difficult |
| Semantic networks | Concepts linked by named relations | Dog —is-a→ Animal | Readable structure; inference semantics must be specified |
| Frames | Slots, values, defaults, inheritance | Student with name, age, program | Convenient entity descriptions; defaults need care |
| Ontologies | Domain classes, properties, relations, axioms | Student is a Person; enrolledIn relates Student to Course | Shared semantics; modeling and reasoning complexity |
| Knowledge graphs | Entities and factual relationships | Anna —studies→ AI | Queryable paths; incomplete or incorrect facts remain possible |
| Embeddings | Continuous vector representations | Similar vectors for cat and dog | Useful similarity; not explicit logical proof |
| Neural/parametric representation | Distributed patterns in weights/biases | Trained model parameters | Flexible learned patterns; individual facts are hard to inspect/update |

The first six emphasize explicit structure. Embeddings and parameters emphasize distributed numerical representations. They can coexist in a hybrid architecture.

## 3. Logical models (slides 10–14; notebook cells 1–2)

A **predicate** expresses a property or relation: `Student(Anna)` has one argument, while `Studies(Anna, AI)` has two. First-order logic (FOL) also uses variables and quantifiers.

$$
Student(Anna),\quad \forall x\,[Student(x)\rightarrow Person(x)]
\quad\Rightarrow\quad Person(Anna).
$$

The general pattern shown on slide 13 is `P(a), ∀x(P(x) → Q(x)) ⇒ Q(a)`: instantiate the general rule for `a`, then apply implication to the known fact.

A second example combines two premises:

$$
Student(x)\land Completed(x,ML)\rightarrow CanStudy(x,DL).
$$

If Anna is a student and has completed Machine Learning, the rule derives eligibility to study Deep Learning. The conclusion is valid relative to these modeled premises; it does not prove that the real-world admission policy has no additional conditions.

### How the SymPy demonstration works

The code creates Boolean symbols `Student_Anna` and `Person_Anna`, combines the fact with `Implies(Student_Anna, Person_Anna)`, and asks whether `KB & ~Person_Anna` is satisfiable.

If there is no satisfying assignment, denying the conclusion contradicts the knowledge base, so the conclusion follows. In notation:

$$
KB\models q\quad\text{when}\quad KB\land\neg q\text{ is unsatisfiable}.
$$

**Important distinction:** this notebook implements a grounded **propositional** instance, not a general FOL reasoner over arbitrary students. A Boolean symbol named `Student_Anna` is not a quantified predicate.

**Supplementary caveat:** check that `KB` itself is consistent. An inconsistent classical knowledge base makes every negated conclusion unsatisfiable and therefore trivializes this entailment test.

Expected printed conclusion is `Person_Anna = TRUE`. The source has no stored result for this cell. SymPy was unavailable in the base runtime, so this cell was inspected rather than executed during note preparation.

## 4. Production rules (slides 15–17)

A rule has the form **IF condition THEN conclusion/action**. Conditions may require several facts. Derived conclusions can trigger further rules.

The diagram's example starts with temperature 95°C and high vibration:

1. `temperature > 90` derives `overheating = True`.
2. `overheating and high_vibration` derives `failure_risk = HIGH`.

The branches also show no overheating when the first condition fails and low failure risk when the combined second condition fails. These are explicit assumptions of the toy example, not universal equipment physics.

A rule trace makes a result explainable: input fact → matching rule → derived fact → later rule. Applications include expert systems, diagnosis, business rules, and DSS. The limitation is the work required to maintain many rules, detect conflicts, and cover exceptions.

**Supplementary equivalent code** (the notebook skips a dedicated rules section):

```python
temperature = 95
high_vibration = True
overheating = temperature > 90
failure_risk = "HIGH" if overheating and high_vibration else "LOW"
print(overheating, failure_risk)  # True HIGH
```

## 5. Semantic networks (slides 18–23; cells 4–8)

Nodes represent concepts/objects; edges carry named relationships. The central example stores:

- Dog —is-a→ Animal
- Dog —has→ Fur
- Dog —can→ Bark

A list of triples preserves the three relations directly. A nested dictionary supports simple lookup: `semantic_network['Dog']['is-a']` returns `Animal`; `['can']` returns `Bark`. NetworkX `DiGraph` supports edges and traversal, while `relation` stores the label.

The saved graph image displays Dog linked to Animal, Fur, and Bark, with relation labels. Layout positions are visual convenience, not knowledge. The drawing uses `spring_layout` without a fixed seed, so positions can vary.

Cell 8 adds Dog —is-a→ Mammal and Mammal —is-a→ Animal, then asks `nx.has_path(G, 'Dog', 'Animal')`. Expected answer: `True`.

**Correction:** a direct Dog→Animal edge already exists, so this result does not demonstrate that a new transitive conclusion was necessary. Also, general path search ignores relation semantics. To infer an `is-a` relation, restrict traversal to `is-a` edges and define that relation as transitive. A path containing `has` or `can` cannot automatically be interpreted as inheritance.

**Implementation limitation:** `DiGraph` stores one edge per ordered node pair. Use another representation if multiple distinct relations between the same pair must coexist; repeated `add_edge` calls can update the existing edge attributes.

## 6. Frames (slides 24–27; cells 10–13)

A **frame** describes a typical entity/situation through **slots** and values:

$$
Frame=\{Slot_1:Value_1,\ldots,Slot_n:Value_n\}.
$$

A richer frame system includes defaults, inheritance, and procedures associated with slots. Slide 27 shows Person → Student → Anna. Person contributes general slots, Student adds educational attributes, and Anna fills concrete values or overrides defaults.

The notebook dictionary contains Anna, age 22, Artificial Intelligence, AITU, Active. Its class version adds nationality and inheritance:

- `PersonFrame`: name, age, nationality; defaults `Unknown`.
- `StudentFrame(PersonFrame)`: inherits those attributes and adds program, university (default AITU), and status (default Active).
- Instance: Anna, 22, Kazakhstan, Artificial Intelligence, AITU, Active.

The class/default examples were executed successfully. Python inheritance demonstrates the organization of slots; it does not automatically supply every capability of a formal frame-based inference system.

## 7. Ontologies (slides 28–30; cells 16–26)

An **ontology** formally specifies a domain's classes, properties, relationships, and constraints/axioms. It defines what kinds of things and relationships are meaningful.

The lecture's university domain includes:

- Student and Professor as subclasses of Person.
- BachelorCourse and MasterCourse as subclasses of Course.
- `enrolledIn`: Student → Course.
- `teaches`: Professor → Course.
- A conceptual `belongsTo`: Course → Program (mentioned in the slides, not implemented in the notebook).

**Visual correction:** one reused small infographic places course classes beneath people in a misleading hierarchy. The larger slide-29 hierarchy and notebook correctly put BachelorCourse/MasterCourse under Course. These notes follow that consistent model.

### Variant 1: Python classes

`Student(Person)` has an `enrolled_courses` list; `Professor(Person)` has a `teaches_courses` list. Anna is enrolled in a MasterCourse called Artificial Intelligence, and Dr. Adamov teaches it. Outputs are Anna, Artificial Intelligence, and three `True` values for the supplied `isinstance` checks.

This is an object-oriented domain model. It demonstrates entities and inheritance but is not itself an OWL ontology with an automated semantic reasoner.

### Variant 2: Owlready2

`get_ontology('http://example.org/university.owl')` establishes an ontology namespace; it does not mean the example has downloaded a real university dataset. Classes extend `Thing` and properties extend `ObjectProperty`. Instances Anna, Smith, and Artificial_Intelligence are then connected.

Cell 24 redundantly declares `enrolledIn` outside the earlier `with onto:` block. For a clean runnable version, retain the property declaration inside cell 23 and omit cell 24. This avoids an unnecessary namespace/redefinition ambiguity. The original cell remains in the code appendix for traceability.

**Clarification:** declaring domain/range axioms is not the same as running Python input validation, and the notebook does not call a reasoner. No automated consistency or inferred-classification result should be claimed from these cells alone. Owlready2 was not installed or executed for these notes.

Notebook `pip install`/`!pip install` cells are interactive installation commands, not ordinary Python script statements. In a terminal, install dependencies separately; in Jupyter, prefer `%pip install ...`.

## 8. Knowledge graphs (slides 31–33; cell 29)

A KG stores entities and relationships, commonly as subject–predicate–object triples. An ontology describes the vocabulary/schema; a graph records facts using that vocabulary. The distinction is functional rather than an absolute separation: graph systems may also store schema knowledge.

Notebook triples:

1. Anna —studiesAt→ University.
2. Anna —studies→ Artificial Intelligence.
3. Artificial Intelligence —includes→ Machine Learning.
4. Machine Learning —includes→ Deep Learning.

The query iterates over Anna's outgoing edges and retains those whose `relation == 'studies'`, yielding Artificial Intelligence. The shortest path is:

`Artificial Intelligence → Machine Learning → Deep Learning`.

The plot uses `spring_layout(..., seed=42)` to make node placement repeatable. No saved output accompanies cell 29. A path shows connectivity; whether the `includes` relationships justify a further domain conclusion depends on defined semantics.

## 9. Embeddings and parametric knowledge (slides 34–38)

Embeddings map an object to a numerical vector. The slide's cat, dog, and car values illustrate how related objects can occupy nearby positions; they are not actual measured embeddings. Similarity depends on the embedding model and metric. Lecture 2's cosine formula applies.

Parametric knowledge is distributed across neural-network weights and biases. The slide changes illustrative weights from `[0.03,−0.12,0.08]` to `[0.74,−0.41,0.62]` to depict training. No loss, dataset, or optimizer is supplied, so these are not reproducible training results.

Embeddings are representations of inputs/entities; parameters define the transformations used to produce or process representations. Both are numeric, but they are not interchangeable concepts.

## 10. Cognitive architectures (slides 39–42)

A **cognitive architecture** organizes perception, memory, knowledge, goals, reasoning, and action into a functioning system. The lecture's wording about “copying thinking” should be read as functional modeling, consistent with Lecture 1's warning against claiming biological equivalence.

| Architecture | Lecture-level description |
|---|---|
| SOAR | State, Operator, And Result: intelligent behavior as states, operator selection, and resulting new states |
| ACT-R | Adaptive Control of Thought—Rational: interacting modules modeling human cognition; associated with John R. Anderson and colleagues at Carnegie Mellon |
| Modern AI architecture | Model components plus context, persistent storage, retrieval, symbolic knowledge, tools, and feedback |

The slides introduce SOAR and ACT-R rather than giving executable implementations or detailed equations. A modern architecture mapping on slide 42 is:

| Function | Example mechanism |
|---|---|
| Perception | Language/vision model |
| Attention | Transformer attention |
| Working memory | Context window |
| Long-term memory | Vector database |
| Knowledge representation | Graphs, rules, embeddings |
| Retrieval | RAG |
| Reasoning | LLM plus symbolic methods |
| Action | Answer or tool call |
| Adaptation | Feedback-driven model or memory updates |

These are examples, not requirements that every system must use a vector database or LLM. Exact structured records can belong in SQL; a deterministic rule engine can support reasoning.

## 11. Supplementary revision questions and answers

1. **Data versus knowledge?** Data are observations; knowledge provides organized relationships/rules used to interpret them.
2. **Predicate versus Boolean symbol?** A predicate accepts arguments; `Student_Anna` in the notebook is one Boolean proposition.
3. **Why test `KB & ~q`?** Unsatisfiability means no model of KB can make q false, assuming KB is consistent.
4. **Rule trace versus graph path?** A trace records inference under rules; a path records connectivity that still needs semantic interpretation.
5. **Frame versus ontology?** A frame packages entity attributes/defaults; an ontology defines formal domain concepts and axioms.
6. **Ontology versus KG?** Vocabulary/schema versus concrete connected facts, with overlap possible in practice.
7. **Embedding versus a rule?** Similarity-based numerical representation versus explicit conditional semantics.
8. **Does graph storage imply reasoning?** No; queries, rules, and interpretation must operate on it.
9. **Does a memory update imply neural learning?** No; parameters may remain fixed while stored facts change.
10. **Why combine methods?** Neural perception can interpret noisy inputs, while explicit rules and graphs support constrained, inspectable decisions.

## 12. Revision summary and verification

Be able to explain and demonstrate all eight representations, trace the Anna inference, distinguish schema from facts, and state what each notebook example actually proves. Pure-Python triple/dictionary, frame, and class examples were executed. SymPy, NetworkX, and Owlready2 examples were inspected with saved outputs where present; unavailable packages prevented execution in the base runtime. No original notebook was modified.

Lecture 2 explains how representations are formed and retrieved. Lecture 3 explains how knowledge is structured and coordinated. Ward's typed graph and explicit rules are direct applications; Assignment 4 can consume eligible actions and an explicit criteria matrix without adding an LLM.

## Appendix — Full lecture notebook code

### Cell 1

```python
!pip install sympy
```

### Cell 2

```python
from sympy import symbols
from sympy.logic.boolalg import Implies
from sympy.logic.inference import satisfiable

# Facts
Student_Anna = symbols("Student_Anna")
Person_Anna = symbols("Person_Anna")

# Rule:
# If Anna is a Student, then Anna is a Person
rule = Implies(Student_Anna, Person_Anna)

# Known fact
fact = Student_Anna

print("Fact:")
print(fact)

print("\nRule:")
print(rule)

# Knowledge Base
knowledge_base = fact & rule

print("\nKnowledge Base:")
print(knowledge_base)

# Check whether Person_Anna follows from the knowledge base
test = knowledge_base & ~Person_Anna

result = satisfiable(test)

if result is False:
    print("\nLogical inference:")
    print("Person_Anna = TRUE")
else:
    print("\nPerson_Anna cannot be inferred.")
```

### Cell 4

```python
semantic_network = [
    ("Dog", "is-a", "Animal"),
    ("Dog", "has", "Fur"),
    ("Dog", "can", "Bark")
]

for subject, relation, obj in semantic_network:
    print(subject, relation, obj)
```

### Cell 5

```python
semantic_network = {
    "Dog": {
        "is-a": "Animal",
        "has": "Fur",
        "can": "Bark"
    }
}
print(semantic_network["Dog"]["is-a"])

print(semantic_network["Dog"]["can"])
```

### Cell 6

```python
import networkx as nx

G = nx.DiGraph()

G.add_edge("Dog", "Animal", relation="is-a")
G.add_edge("Dog", "Fur", relation="has")
G.add_edge("Dog", "Bark", relation="can")

for source, target, data in G.edges(data=True):
    print(source, data["relation"], target)
```

### Cell 7

```python
import networkx as nx
import matplotlib.pyplot as plt

G = nx.DiGraph()

G.add_edge("Dog", "Animal", relation="is-a")
G.add_edge("Dog", "Fur", relation="has")
G.add_edge("Dog", "Bark", relation="can")

pos = nx.spring_layout(G)

nx.draw(
    G,
    pos,
    with_labels=True,
    node_size=3000,
    font_size=12,
    arrows=True
)

labels = nx.get_edge_attributes(G, "relation")
nx.draw_networkx_edge_labels(G, pos, edge_labels=labels)

plt.show()
```

### Cell 8

```python
G.add_edge("Dog", "Mammal", relation="is-a")
G.add_edge("Mammal", "Animal", relation="is-a")

print(nx.has_path(G, "Dog", "Animal"))
```

### Cell 10

```python
student_frame = {
    "Name": "Anna",
    "Age": 22,
    "Program": "Artificial Intelligence",
    "University": "AITU",
    "Status": "Active"
}

print(student_frame)
```

### Cell 11

```python
class PersonFrame:
    def __init__(
        self,
        name="Unknown",
        age="Unknown",
        nationality="Unknown"
    ):
        self.name = name
        self.age = age
        self.nationality = nationality

class StudentFrame(PersonFrame):
    def __init__(
        self,
        name="Unknown",
        age="Unknown",
        nationality="Unknown",
        program="Unknown",
        university="AITU",
        status="Active"
    ):

        # Inherit slots from Person
        super().__init__(
            name,
            age,
            nationality
        )

        # Student-specific slots
        self.program = program
        self.university = university
        self.status = status
```

### Cell 12

```python
anna = StudentFrame(
    name="Anna",
    age=22,
    nationality="Kazakhstan",
    program="Artificial Intelligence"
)
```

### Cell 13

```python
print("=== STUDENT FRAME ===")

print("Name:", anna.name)
print("Age:", anna.age)
print("Nationality:", anna.nationality)
print("Program:", anna.program)
print("University:", anna.university)
print("Status:", anna.status)
```

### Cell 16

```python
class Person:
    pass
class Student(Person):
    def __init__(self, name):
        self.name = name
        self.enrolled_courses = []
class Professor(Person):
    def __init__(self, name):
        self.name = name
        self.teaches_courses = []
class Course:
    def __init__(self, title):
        self.title = title
class BachelorCourse(Course):
    pass
class MasterCourse(Course):
    pass
```

### Cell 17

```python
student = Student("Anna")
professor = Professor("Dr.Adamov")
course = MasterCourse("Artificial Intelligence")
```

### Cell 18

```python
student.enrolled_courses.append(course)
professor.teaches_courses.append(course)
```

### Cell 19

```python
print(student.name)
print(student.enrolled_courses[0].title)
```

### Cell 20

```python
print(isinstance(student, Person))
print(isinstance(course, MasterCourse))
print(isinstance(course, Course))
```

### Cell 22

```python
pip install owlready2
```

### Cell 23

```python
from owlready2 import *

onto = get_ontology("http://example.org/university.owl")
with onto:
    class Person(Thing):
        pass
    class Student(Person):
        pass
    class Professor(Person):
        pass
    class Course(Thing):
        pass
    class BachelorCourse(Course):
        pass
    class MasterCourse(Course):
        pass
    class enrolledIn(ObjectProperty):
        domain = [Student]
        range = [Course]
    class teaches(ObjectProperty):
        domain = [Professor]
        range = [Course]
```

### Cell 24

```python
class enrolledIn(ObjectProperty):
    domain = [Student]
    range = [Course]
```

### Cell 25

```python
anna = Student("Anna")
smith = Professor("Smith")
ai = MasterCourse("Artificial_Intelligence")
```

### Cell 26

```python
anna.enrolledIn.append(ai)
smith.teaches.append(ai)
```

### Cell 28

```python
!pip install networkx
```

### Cell 29

```python
import networkx as nx
import matplotlib.pyplot as plt
# --------------------------------
# 1. Create Knowledge Graph
# --------------------------------
KG = nx.DiGraph()
# --------------------------------
# 2. Add knowledge
# --------------------------------
KG.add_edge(
    "Anna",
    "University",
    relation="studiesAt"
)
KG.add_edge(
    "Anna",
    "Artificial Intelligence",
    relation="studies"
)
KG.add_edge(
    "Artificial Intelligence",
    "Machine Learning",
    relation="includes"
)
KG.add_edge(
    "Machine Learning",
    "Deep Learning",
    relation="includes"
)
# --------------------------------
# 3. Display knowledge
# --------------------------------
print("=== KNOWLEDGE GRAPH ===")

for subject, obj, data in KG.edges(data=True):
    print(
        subject,
        "→",
        data["relation"],
        "→",
        obj
    )
# --------------------------------
# 4. Query the graph
# --------------------------------
print("\n=== QUERY ===")

for target in KG.successors("Anna"):
    relation = KG["Anna"][target]["relation"]
    if relation == "studies":
        print("Anna studies:", target)
# --------------------------------
# 5. Find a knowledge path
# --------------------------------
path = nx.shortest_path(
    KG,
    source="Artificial Intelligence",
    target="Deep Learning"
)
print("\nKnowledge path:")
print(" → ".join(path))
# --------------------------------
# 6. Visualize Knowledge Graph
# --------------------------------
pos = nx.spring_layout(KG, seed=42)
plt.figure(figsize=(12, 7))
nx.draw(
    KG,
    pos,
    with_labels=True,
    node_size=4000,
    font_size=10,
    arrows=True
)
edge_labels = nx.get_edge_attributes(
    KG,
    "relation"
)
nx.draw_networkx_edge_labels(
    KG,
    pos,
    edge_labels=edge_labels,
    font_size=9
)
plt.title("Knowledge Graph")

plt.show()
```
