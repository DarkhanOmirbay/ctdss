# Lecture 2 — Perception, Attention, Memory, and Learning

## Sources and coverage

| Source | Coverage |
|---|---|
| `Лекция_2_Cognitive Processes.pptx` | Slides 1–60; rendered diagrams, formulas, and notes checked; notes contain slide-number placeholders rather than additional teaching content |
| `Lecture2_1.ipynb` | Cells 0–13, including saved tensor shapes and all feature-map images |
| `Lecture 2_2.ipynb` | Cell 0 attention calculation and output; cell 1 image of its computational sequence |
| `Lecture 2_3.ipynb` | Cell 0 cosine-similarity calculation and output |
| `image.jpg` | 1600 × 900 RGB photograph of a building, garden, sky, and people; input to the CNN examples |
| `Сокращения.docx` | All 20 glossary entries, integrated below |
| `Lecture 2 – Self-Check Questions.docx` | All 35 questions answered in source order |
| Root course syllabus | Week 2 outline and learning-outcome rubric; root PDF is a scanned syllabus, not a textbook |

Notebook cell numbers in these notes are zero-based. Code reproduced in the appendix is lecture code; clarifications and supplementary material are explicitly identified.

## 1. Functions, mechanisms, and the processing pipeline (slides 1–13)

A **cognitive function** is a role; an **algorithm** is one possible implementation. Perception can use a CNN for images, an ASR model for speech, or conventional feature extraction for sensors. One model can serve several functions; a function need not occupy a separate software module.

Three useful architectural levels are raw input, representation, and decision. The image-only diagram on slide 11 expands these to:

**Raw data → acquisition → preprocessing → feature/representation extraction → AI model → interpretation.**

Preprocessing removes irrelevant variation, validates inputs, and puts them into the model's expected format. For images this may include resizing, cropping, scaling pixel intensities, and channel normalization. A **feature representation** contains properties useful for a task; it is not just the unchanged input.

| Modality | Raw input | Possible representation |
|---|---|---|
| Vision | Pixels | Feature maps, patches, object detections |
| Text | Characters/tokens | Token IDs and contextual embeddings |
| Speech | Waveform | Acoustic features or transcript |
| LiDAR | Point cloud | Objects, positions, or spatial features |
| IoT | Sensor readings | Filtered time series and extracted features |
| Video | Frame sequence | Objects and motion across time |
| User behavior | Clicks/events | Preferences, counts, or sequence embeddings |

The autonomous-driving example combines camera, LiDAR, radar, and GPS. Perception identifies vehicles, pedestrians, and lights; selection focuses on a pedestrian 12 m ahead; decision logic considers the intersecting trajectory and produces braking. The distance is a teaching example, not a complete braking policy.

For a classifier, `P(y | x)` denotes a class probability given an input. A simple prediction rule is:

$$
\hat y=\arg\max_y P(y\mid x).
$$

Slide 12 shows cat 0.02, car 0.91, bus 0.05, so car is largest. These three displayed values sum to 0.98; treat them as a partial/illustrative display, not a complete normalized distribution. Classification alone does not determine every downstream action.

## 2. CNNs, feature maps, and ViTs (slides 14–18)

A **convolutional neural network (CNN)** uses filters that examine local neighborhoods. Different filters produce different **feature maps**, showing spatial responses to their kernels. Stacked layers can build increasingly complex representations: edges → textures → shapes → parts → objects.

The lecture's 2D formula is:

$$
Y(i,j)=\sum_m\sum_n X(i+m,j+n)K(m,n),
$$

where `X` is the input, `K` a kernel, and `Y` a feature map. **Clarification:** this unflipped-kernel convention is cross-correlation, conventionally called convolution in neural-network libraries. A real multichannel layer also sums over input channels and may add a bias.

### Notebook 1, cells 0–12: a random convolution

1. Open `image.jpg` and convert to RGB.
2. Resize to 224 × 224 and convert to a tensor, shape `[3,224,224]`.
3. Add batch dimension: `[1,3,224,224]`.
4. Apply `Conv2d(3,16,kernel_size=3)` with default stride 1 and padding 0.
5. Obtain `[1,16,222,222]` and display six maps.

For dilation 1, output height is

$$
H_{out}=\left\lfloor\frac{H_{in}+2P-K}{S}\right\rfloor+1.
$$

`H_in` is input height, `P` padding, `K` kernel size, and `S` stride. Here `(224−3)/1+1=222`; width is identical. **Correction:** the notebook omits the floor, which matters for non-divisible cases. The more general formula replaces `K` with `D(K−1)+1` for dilation `D`.

The 16 outputs come from 16 independent filters, each spanning the three input channels. The rendered maps show different contrasts around the building, sky, and edges. The layer is randomly initialized and untrained. Calling these “16 learned feature maps” in cell 11 is misleading; cell 12 correctly explains that no feature learning has occurred. Numerical outputs vary across runs without a seed.

### Notebook 1, cell 13: a pretrained first layer

The example loads ResNet18 default pretrained weights, switches to evaluation mode, uses the weights' prescribed transforms, and evaluates only `model.conv1` under `torch.no_grad()`.

Saved output: `[1,3,224,224] → [1,64,112,112]`. Its first layer has kernel 7, stride 2, padding 3: `floor((224+6−7)/2)+1=112`. Eight maps are displayed. They show different edge/texture responses. This is feature extraction from a pretrained layer, not training or full image classification.

Dependencies: PyTorch, torchvision, Pillow, matplotlib; pretrained weights require an initial download unless cached. Original outputs were inspected; the heavyweight pretrained model was not downloaded again for these notes.

### Vision Transformer (ViT)

Split an image into patches, map patch `x_i` to embedding `e_i ∈ R^d`, then use attention to relate patches. CNNs emphasize local operations and hierarchical receptive fields; the lecture's standard ViT uses global attention among patch representations. The difference is an architectural emphasis, not a claim that a deep CNN can never incorporate distant information.

## 3. Text, embeddings, and multimodal perception (slides 19–22)

Text pipeline: text → tokenization → token IDs → embedding lookup → contextual Transformer representations. Tokens may be subwords or other units, not necessarily complete words.

An **embedding** is a numerical representation whose geometry captures useful learned features. Its coordinates permit mathematical comparison; individual coordinates usually do not correspond to a single named concept.

**Numerical correction, slide 20:** using its exact three-dimensional vectors and cosine similarity gives:

| Query `[0.90,0.81,0.12]` compared with | Recalculated cosine |
|---|---:|
| Sentence 1 `[0.91,0.82,0.10]` | 0.99984969 |
| Sentence 2 `[0.88,0.79,0.14]` | 0.99981771 |
| Sentence 3 `[0.05,0.08,0.95]` | 0.19266435 |

The printed 0.96, 0.98, 0.11 scores and sentence-2 winner do not follow from these vectors. Both AI-related sentences remain much closer than the weather sentence, but sentence 1 is marginally closer numerically. These are toy vectors, not actual model embeddings.

**Multimodal perception** combines distinct input types into shared/aligned representations. Slide 22's industrial example fuses a crack image, increased vibration measurements, and a bearing-temperature text log. Its 0.94 failure probability is illustrative; the diagram provides no trained model or calibration evidence.

## 4. Attention: complete calculation (slides 23–36)

Numerical representation does not imply equal relevance. Attention computes how strongly one representation should draw information from others.

- **Query Q:** what information the current position seeks.
- **Key K:** representations against which a query is matched.
- **Value V:** information aggregated using the match weights.

They are vectors, not literal words. With input representations `X`, learned matrices produce `Q=XW_Q`, `K=XW_K`, `V=XW_V`.

$$
A=\operatorname{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right),\qquad O=AV.
$$

`d_k` is key/query dimension. `QKᵀ` computes pairwise compatibility; scaling controls dot-product magnitude; row-wise softmax makes nonnegative weights summing to one; multiplying by `V` forms a weighted sum. For a row `z`, `softmax(z)_i=exp(z_i)/Σ_j exp(z_j)`. Subtracting the row maximum before exponentiating improves numerical stability without changing the result.

### Notebook 2, cell 0

`Q=[1,0]`, keys `[1,0]`, `[0.5,0.5]`, `[0,1]`, values `[10,0]`, `[5,5]`, `[0,10]`.

- Raw dot products: `[1,0.5,0]`.
- Divide by `sqrt(2)`: `[0.707107,0.353553,0]`.
- Softmax: approximately `[0.455527,0.319866,0.224607]`.
- Weighted values: approximately `[6.1546,3.8454]`.

Shapes: `Q` is 1 × 2, `K` and `V` are 3 × 2, scores/weights are 1 × 3, output is 1 × 2. The accompanying image depicts query → key similarity → softmax → weights → weighted sum. There is no training in this example: all vectors are supplied manually.

**Self-attention:** Q, K, V come from the same sequence. The lecture's sentence relates “it” to “assignment.” Its printed attention numbers are pedagogical, not model measurements.

**Cross-attention:** queries come from one representation; keys/values from another. A text question about a car's color attends to image patches. The displayed car/road/tree/person weights are 0.82/0.05/0.04/0.09; the example answer is “The car is red.” Cross-attention can also connect two text sequences.

**Multi-head attention:** separate learned projections allow different relationships to be represented:

$$
h_i=Attention(QW_i^Q,KW_i^K,VW_i^V),
$$
$$
MultiHead(Q,K,V)=Concat(h_1,\ldots,h_h)W^O.
$$

Heads need not have fixed human-interpretable roles. Mathematical attention is not proof of awareness, and attention weights alone are not a complete causal explanation of a model output.

## 5. Memory and retrieval (slides 37–42)

| Memory | Mechanism | Strength and limitation |
|---|---|---|
| Parametric | Trained weights/biases | Fast inference; facts are hard to update individually and may be outdated |
| Contextual/working | Current instructions, query, history, retrieved documents | Directly available for inference; limited context capacity |
| External | SQL/NoSQL, vector stores, knowledge graphs | Explicit persistent storage; requires suitable retrieval |
| Application/episodic | Saved interactions/events | Supports continuity; only affects behavior if retrieved and used |

The external-memory diagram connects the model to a memory layer and then to structured databases, vector search, and a graph. These have different query semantics; a vector store is not automatically a substitute for exact SQL records.

Training seeks parameters `θ* = argmin_θ L(θ)`, where `L` is the training loss. Context changes can alter output without changing `θ`.

For nonzero vectors:

$$
cos(a,b)=\frac{a\cdot b}{\|a\|_2\|b\|_2}
=\frac{\sum_i a_ib_i}{\sqrt{\sum_i a_i^2}\sqrt{\sum_i b_i^2}}.
$$

Range is −1 to 1; for nonnegative vectors it is 0 to 1. One means the same direction, zero means orthogonality, and −1 opposite directions. Zero vectors need an explicit handling policy. Geometric similarity is not proof that two factual statements agree.

Notebook 3 uses query `[0.2,0.8,0.1]` and obtains **0.97849719** for `[0.3,0.7,0.2]`, versus **0.36482423** for `[0.9,0.1,0.4]`. The first document is retrieved first under cosine ranking.

**RAG:** query → retrieval → relevant documents → model context → generated answer. Retrieval augments available information without necessarily retraining the model.

## 6. Learning and integration (slides 43–59)

| Learning/adaptation type | Signal and change |
|---|---|
| Supervised learning | Labeled examples `(x,y)` guide parameter updates |
| Self-supervised learning | Targets derived from data structure, such as next-token prediction |
| Reinforcement learning | Reward from environment interaction guides a policy |
| Fine-tuning | Additional parameter training on selected data |
| In-context learning | Examples in context change behavior without weight updates |

**Supplement for the self-check document:** representation learning learns useful features rather than relying entirely on manually designed measurements. In RL, state describes the situation, action is a choice, reward evaluates an outcome, and policy maps states to actions or action probabilities. Continual learning updates across ongoing data/tasks. Catastrophic forgetting occurs when updates useful for new tasks degrade earlier capabilities. Replay, regularization protecting important weights, and separate/adaptable parameter components can reduce it; they do not universally eliminate it.

The diagram on slide 46 closes a loop: perception → representation → attention, with working/external memory → reasoning/decision → action → environment → feedback/learning → updated model or policy.

### AI tutor example

This lecture changes the equation to `2x+5=15`, with student answer `x=10`. Correct steps are `2x=10`, then `x=5`. Matching an intermediate result suggests the division was omitted, but does not prove it.

The illustrative student profile stores linear-equation mastery 62%, fractions 84%, four subtraction errors, three division errors, and two correct answers in the last five attempts. These are example records. Retrieval informs a hint about dividing both sides by two. Feedback updates the profile and selects `3x=18` as a simpler next exercise.

The complete architecture on slides 56/58 connects a parser, representations, attention, student memory, mathematical knowledge, reasoning, error identification, a response, and feedback. Updating a student record demonstrates application adaptation, not necessarily neural-network retraining.

## 7. Glossary from `Сокращения.docx`

| Term | Expansion / meaning |
|---|---|
| CNN | Convolutional Neural Network |
| ViT | Vision Transformer |
| ASR | Automatic Speech Recognition: speech-to-text |
| NLP | Natural Language Processing |
| Sensor fusion | Combining complementary sensor observations |
| Self-attention | Attention within one representation sequence |
| Cross-attention | Attention from one sequence to another |
| Context | Information available to a model in its current computation |
| Vector DB | Database supporting vector storage and similarity retrieval |
| RAG | Retrieval-Augmented Generation |
| KG | Knowledge Graph: entities and typed relationships |
| ML | Machine Learning |
| DL | Deep Learning: multilayer neural methods within ML |
| RL | Reinforcement Learning |
| Fine-tuning | Additional training of an already pretrained model |
| Rules | Explicit IF–THEN inference or action conditions |
| LLM | Large Language Model |
| Probabilistic inference | Updating/deriving conclusions using probabilities |
| Classifier | Assigns inputs to one or more classes |
| Policy | Maps a state to an action or action distribution |
| Planner | Constructs actions toward a goal |

## 8. Answers to all self-check questions

1. **Perception:** computational acquisition, transformation, and interpretation of environmental data.
2. **Inputs:** images, text, speech, video, point clouds, sensors, and behavioral events.
3. **Pipeline:** acquisition, preprocessing, representation extraction, modeling, interpretation.
4. **Raw versus features:** measurements versus task-useful properties derived from them.
5. **Preprocessing:** supplies the expected scale/shape and removes irrelevant variation; resize, crop, normalize, and validate image channels.
6. **Feature map:** spatial filter responses generated by applying a kernel across an input.
7. **Several maps:** each output channel has a different filter and bias.
8. **CNN versus ViT:** local hierarchical filtering versus patch embeddings related through attention.
9. **Text representation:** tokenization → IDs → embeddings → contextual representations.
10. **Embedding:** numerical features supporting similarity and further neural computation.
11. **Multimodal example:** industrial monitoring combines crack images, vibration signals, and text logs.
12. **Why attention:** numeric encoding does not determine which inputs matter for the current computation.
13. **Q/K/V:** seeking information, matching information, and information to aggregate.
14. **Attention formula:** dot products, dimension scaling, softmax, weighted sum of values.
15. **Softmax:** turns scores into a normalized nonnegative weighting over positions.
16. **Self versus cross:** same source for Q/K/V versus a different source for queries.
17. **Multiple heads:** different learned projections represent different relationships concurrently.
18. **Human equivalence:** artificial attention is a mathematical operation, not evidence of consciousness.
19. **Memory:** mechanisms retaining and making information available for later computation.
20. **Memory types:** parameters hold learned patterns, context holds active input, external stores hold retrievable records.
21. **Knowledge in parameters:** training changes weights to fit patterns in data; facts are distributed rather than stored as individually addressable records.
22. **Context window:** finite sequence capacity for current processing, a functional working-memory analogy.
23. **Cosine retrieval:** embed query/documents consistently, compare directions, and rank similarities.
24. **Learning:** experience changes parameters, representations, a policy, or system behavior; specify which actually changes.
25. **Learning signals:** labels, self-derived targets, or environmental rewards respectively.
26. **Representation learning:** the model learns features; manual engineering defines them explicitly beforehand.
27. **RL components:** state is situation; action is choice; reward is feedback; policy selects actions.
28. **Continual learning:** learning across continuing experience/tasks, useful when environments and data evolve.
29. **Forgetting:** new-task updates overwrite parameter configurations useful for earlier tasks.
30. **Mitigation:** replay old examples, constrain important parameter changes, or use additional/separate parameters.
31. **Interconnection:** perception forms representations, attention selects, memory supplies context, and learning changes later behavior.
32. **Why multiple components:** networks, precise databases, persistent memory, retrieval, and explicit decision constraints solve different needs.
33. **Vehicle architecture:** cameras/LiDAR → detection and fusion → trajectory/risk selection → maps/history → trained prediction plus constrained planner → steering/braking.
34. **Tutor memory:** mastery estimates, error types, attempts, and prior hints; retrieve these to choose relevant remedial exercises.
35. **Supplementary Ward architecture:** CSV/text/photo → pandas validation, lexicon parsing, ViT inference → numerical state and food concepts → importance scoring/confidence filter → SQL history/preferences → rule-based eligible action ranking → explained coaching output. Different modalities can use different algorithms.

## 9. Revision summary and verification

Know the tensor shapes, attention calculation, cosine formula, four memory mechanisms, and training-versus-context distinction. The supplied notebook outputs and images were inspected; lightweight arithmetic was independently recalculated. The original CNN/ResNet notebooks were not re-executed or altered. The source code is included below for study and reproduction.

Lecture 1 named the functions; this lecture explains computational mechanisms. Lecture 3 extends the memory/knowledge discussion to explicit representations. Assignment 3 needs observable outputs from these components; Assignment 4 adds a formal selection model after eligibility checks.

## Appendix — Lecture notebook code

### Lecture2_1.ipynb

Cell 0:

```python
import torch
import torch.nn as nn
from torchvision import transforms
from PIL import Image
import matplotlib.pyplot as plt
```

Cell 1:

```python
# 1. Load image
image_path = "image.jpg"

img = Image.open(image_path).convert("RGB")

print("Original image size:", img.size)
```

Cell 2:

```python
# 2. Preprocessing
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor()
])

image_tensor = transform(img)

print("Tensor shape before batch:", image_tensor.shape)
```

Cell 4:

```python
# Add batch dimension
# [3, 224, 224] -> [1, 3, 224, 224]

image_tensor = image_tensor.unsqueeze(0)

print("Tensor shape after batch:", image_tensor.shape)
```

Cell 5:

```python
# 3. Convolutional layer
conv = nn.Conv2d(
    in_channels=3,
    out_channels=16,
    kernel_size=3
)
```

Cell 8:

```python
# 4. Extract feature maps
features = conv(image_tensor)

print("Input shape:", image_tensor.shape)
print("Feature maps shape:", features.shape)
```

Cell 9:

```python
# 5. Display original image
plt.figure(figsize=(6, 6))
plt.imshow(img)
plt.title("Original Image")
plt.axis("off")
plt.show()
```

Cell 10:

```python
# 6. Display several feature maps

feature_maps = features.squeeze(0).detach()

print("Feature maps:", feature_maps.shape)

for i in range(6):

    plt.figure(figsize=(5, 5))

    plt.imshow(
        feature_maps[i],
        cmap="gray"
    )

    plt.title(f"Feature Map {i + 1}")

    plt.axis("off")

    plt.show()
```

Cell 13:

```python
import torch
from torchvision import models, transforms
from PIL import Image
import matplotlib.pyplot as plt


# Load pretrained ResNet18
model = models.resnet18(
    weights=models.ResNet18_Weights.DEFAULT
)

model.eval()


# Get first convolutional layer
first_conv = model.conv1


# Load image
img = Image.open("image.jpg").convert("RGB")


# ResNet preprocessing
transform = models.ResNet18_Weights.DEFAULT.transforms()

image_tensor = transform(img).unsqueeze(0)


# Extract feature maps
with torch.no_grad():
    feature_maps = first_conv(image_tensor)


print("Input:", image_tensor.shape)
print("Feature maps:", feature_maps.shape)


feature_maps = feature_maps.squeeze(0)


# Show original image
plt.figure(figsize=(6, 6))
plt.imshow(img)
plt.title("Original Image")
plt.axis("off")
plt.show()


# Show first 8 feature maps
for i in range(8):

    plt.figure(figsize=(5, 5))

    plt.imshow(
        feature_maps[i],
        cmap="gray"
    )

    plt.title(f"Feature Map {i + 1}")

    plt.axis("off")

    plt.show()
```

### Lecture 2_2.ipynb

Cell 0:

```python
import torch
import torch.nn.functional as F
import math

Q = torch.tensor([[1.0, 0.0]])
K = torch.tensor([
    [1.0, 0.0],
    [0.5, 0.5],
    [0.0, 1.0]
])

V = torch.tensor([
    [10.0, 0.0],
    [5.0, 5.0],
    [0.0, 10.0]
])

scores = Q @ K.T
scores = scores / math.sqrt(K.shape[1])

weights = F.softmax(scores, dim=-1)

output = weights @ V

print("Scores:", scores)
print("Attention weights:", weights)
print("Output:", output)
```

### Lecture 2_3.ipynb

Cell 0:

```python
from sklearn.metrics.pairwise import cosine_similarity

query = [[0.2, 0.8, 0.1]]
doc1  = [[0.3, 0.7, 0.2]]
doc2  = [[0.9, 0.1, 0.4]]

print(cosine_similarity(query, doc1))
print(cosine_similarity(query, doc2))
```
