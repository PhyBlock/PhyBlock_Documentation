# PhyBlock 1.0 overview

PhyBlock 1.0 assesses vision-language models (VLMs) on physical understanding and planning through
robotic 3D block assembly. It combines a four-level assembly planning task with targeted visual
question answering (VQA) samples.

| | |
|---|---|
| Assembly planning tasks | 400, over four difficulty levels |
| VQA samples | 2,200 on 16 question types |
| Models evaluated in the paper | 21 VLMs |
| Evaluation axes | partial completion, failure diagnosis, planning robustness |

## Assembly planning

The model sees the goal structure and an image of 16 candidate blocks, each in a specific
orientation with an index. It outputs the sequence of candidate indices that builds the structure.
The predicted sequence is scored against the ground truth with precision, recall and F1,
respecting block dependencies (a block counts only once the blocks it rests on are placed).

Scenes are annotated with difficulty levels 2–4 (123, 158 and 119 scenes in the released goal
files). The evaluation script scores levels 2–4 on block type, colour and orientation, and adds a
level-1 score over the level-2 scenes with fewer than 7 blocks that ignores orientation (block
selection only).

## VQA

The 16 question types are grouped into object property (shape, colour, size, number), object
relationship (relative and absolute position, dependency, rotation), scene understanding (object,
layer and type counting, viewpoint) and dynamic reasoning (counterfactual, predictive, ordering,
affordance).

## Data and code

- Dataset: <https://huggingface.co/datasets/PhyBlock/PhyBlock_Benchmark>
- Code: <https://github.com/PhyBlock/PhyBlock>
- Evaluation workflow: [Evaluation](evaluation.rst)
