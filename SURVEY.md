# Face & Deepfake Trends at ICLR 2024–2027: a short survey of the field

## Introduction and scope

Faces sit where several research communities meet. The same image of a face can be used to establish who a person is, to read what they feel or how they move, to generate a convincing new video of them, to decide whether a video of them is genuine, or to attack, protect or audit the systems that do all of this. This survey summarises the state of the field in December 2026 across five areas, as context for the ICLR submission trends shown on the [main page](index.html#overview).

**Scope.** The five areas are (1) face recognition & identity; (2) facial analysis & understanding, including face understanding by multimodal large language models (MLLMs/VLMs); (3) face generation, editing & avatars; (4) deepfake & synthetic-media forensics, including detection of AI-generated images, video and audio; and (5) face security, privacy & fairness: anti-spoofing, adversarial attacks, anonymisation, protective perturbations and demographic bias. Out of scope: papers that use face datasets such as CelebA or FFHQ only as generic benchmarks, other senses of the word "face", detection or watermarking of LLM-generated text, and body pose without faces.

Each area section describes what the area studies, its main directions, how it reached its current state, its key datasets, its open problems, and what kind of face work tends to appear at ICLR rather than at vision venues. Citations [n] refer to the single reference list at the end of the page.

## Area 1. Face recognition & identity

### What the area studies

Face recognition (FR) learns an identity representation. A network maps an aligned face image to an embedding in which images of the same person lie close together and images of different people lie far apart. One embedding serves four tasks: 1:1 verification (same person or not), 1:N identification against an enrolled gallery, open-set search (the probe may be nobody enrolled), and clustering or retrieval of unlabelled faces. Results are reported as pair-verification accuracy, true-accept rate at a fixed false-accept rate (TAR@FAR), rank-1 accuracy, and false-negative and false-positive identification rates for open-set search. Two surveys trace the path from hand-crafted features to deep embeddings [1, 2].

Boundaries with the other areas of this site: face detection, alignment, attributes and face question answering by MLLMs belong to facial analysis. Identity-preserving generation, which uses FR embeddings as conditions and as a metric, belongs to generation. Spoofing, attacks on FR systems, anonymisation and demographic bias belong to security, privacy and fairness. Identity cues used to catch deepfakes belong to forensics.

### Sub-directions

| id | Direction | One-sentence definition |
|---|---|---|
| recog.embed | Embedding learning | Losses (margin-based softmax, sample-to-sample), backbones (CNN to ViT) and large-scale training recipes that make identity embeddings discriminative. |
| recog.hard | Hard conditions | Recognition when faces are low-resolution, distant, occluded or masked, at another age or pose, in another spectrum (NIR, thermal, sketch), or given as a video or image set. |
| recog.synth | Synthetic identities | Generating face datasets of non-existent people, by rendering, GANs or identity-conditioned diffusion, to train or test FR without scraped real faces. |
| recog.found | Foundation models and MLLMs | Adapting general vision or vision-language foundation models to FR, and measuring what multimodal LLMs know, leak or can unlearn about identity. |
| recog.cluster | Clustering, search, open-set | Grouping unlabelled faces by identity, searching large galleries, and rejecting probes of people who are not enrolled. |
| recog.eval | Quality, uncertainty, evaluation | Face image quality, uncertainty and calibration of similarity scores, benchmark protocols, demographic differentials and dataset governance. |

### How the field got here

LFW [3] made unconstrained pair verification the standard test. DeepFace [4] approached human-level LFW accuracy with a deep network, and FaceNet [5] trained one compact embedding with a triplet loss for verification and clustering alike. Two engines then drove progress. The first was data: crawled web datasets grew from CASIA-WebFace [6] to MS-Celeb-1M [7], VGGFace2 [8] and WebFace260M [9]. The second was margin-based softmax losses that normalise embeddings onto a hypersphere and enforce a margin between identities: SphereFace [10], CosFace [11] and ArcFace [12]. Later variants tie the margin to image quality. MagFace links feature norm to quality [13], and AdaFace adapts the margin to it, emphasising hard samples only when image quality is high [14]. SphereFace2 (ICLR 2022) replaced multi-class softmax with one-vs-all binary classification [15], and Partial FC made training with millions of identities tractable by sampling class centres [16].

By the early 2020s LFW was saturated. Evaluation moved to template protocols at very low false-accept rates (IJB-B, IJB-C) [17, 18], cross-pose and cross-age pairs (CFP-FP, AgeDB, CALFW) [19–21] and native low-resolution faces (TinyFace) [22].

### What changed in 2023–2026

**Transformers needed face-specific recipes.** ViTs did not transfer to FR out of the box. TransFace calibrates ViT training with patch-level augmentation and hardness-aware sample mining [23]. KP-RPE ties position encodings to facial keypoints so that ViTs tolerate misalignment [24]. TopoFR aligns the topology of the input and embedding spaces [25]. LVFace trains large ViTs with progressive cluster optimisation and ranked first on the ICCV-21 masked-FR (MFR-Ongoing) leaderboard as of March 2025 [26, 27]. Self-supervised pre-training on unlabelled faces, such as landmark-based LAFS, helps when labels are scarce [28].

**Foundation models arrived but did not replace FR networks.** FaRL learned general facial representations from image-text pairs [29]. FRoundation found that DINOv2 and CLIP trail dedicated FR networks off the shelf but become competitive after LoRA fine-tuning, especially with few training identities [30]. The IJCB 2026 AFMFR competition made this the task itself: adapt CLIP ViT-L/14 to FR using only synthetic identities [31].

**Synthetic data became a research line of its own.** Ethical and legal pressure on web-scraped datasets [32, 33] pushed the community toward training on people who do not exist. Early sets used GANs or graphics rendering [34, 35]. Identity-conditioned diffusion improved realism and identity consistency [36–38]. The core trade-off is many well-separated identities against enough variation within each. ICLR 2025 accepted three answers to it: HyperFace packs identities on the embedding hypersphere [39], Vec2Face generates faces from loosely constrained identity vectors [40], and UIFace raises intra-class diversity [41]. Vec2Face+ reports the first synthetic set to beat CASIA-WebFace on average accuracy [42]. IDperturb (CVPR 2026) adds controlled angular perturbations [43], and IDPrior learns a prior over identity embeddings [44]. Competitions standardised the protocols [45, 46], and reviews compare synthetic with real training data [47, 48].

**Multimodal LLMs were tested as face verifiers.** After a first look at ChatGPT for face biometrics [49], a zero-shot benchmark on LFW, CALFW, CPLFW, CFP, AgeDB and RFW found that MLLMs capture useful semantic cues but lag specialised FR models where high precision is needed [50]. A CVPR 2026 workshop benchmark measures their gender and ethnicity bias in verification [51]. Face-understanding benchmarks for MLLMs include recognition sub-tasks [52, 53]. The same capability creates privacy risk: VLMs can leak identities even when their alignment data are anonymised [54], and FIUBench (ICLR 2025) measures how well VLMs unlearn fictitious facial identities [55].

**Identity encoders became infrastructure for generation.** FR embeddings now condition identity-preserving generators such as Arc2Face and InstantID [38, 56], and ArcFace-style cosine similarity is a common identity-preservation score. Many papers that mention an FR model are therefore generation papers, which this site's rules must recognise.

### Hard conditions, clustering and evaluation practice

Unconstrained capture remains the main stress test. Surveillance-video and long-range benchmarks (IJB-S, BRIAR) [57, 58] and whole-body systems at distance and altitude [59] combine low resolution, blur and atmospheric turbulence. Masked faces had a dedicated challenge [27]. Age-invariant methods decorrelate identity from age features [60]. Heterogeneous FR maps thermal, NIR or sketch images into a visible-light embedding [61]. Set-based methods aggregate many video frames into one template [62].

Face clustering moved from linkage prediction with graph networks [63–65] to transformers that predict neighbours robustly under noise [66]. Open-set identification needs calibrated rejection of unknown people, not closed-set accuracy [67].

Quality and uncertainty are now part of the pipeline: probabilistic embeddings [68], unsupervised and classifiability-based quality scores [69–71], and quality-aware training such as MagFace and AdaFace. An ICLR 2024 paper proved asymptotic guarantees for empirical ROC curves of similarity scores and showed that a recentred bootstrap is needed for valid uncertainty on performance and fairness metrics [72]. Demographic differentials are measured in NIST evaluations [73, 74] and on balanced benchmarks such as RFW and BFW [75–77]. Dataset governance changed practice too. MS-Celeb-1M was withdrawn but kept circulating through derivatives [32], and the EU AI Act prohibits building facial-recognition databases by untargeted scraping of facial images from the internet or CCTV footage [33].

### Key datasets and benchmarks

| Role | Datasets |
|---|---|
| Training, real | CASIA-WebFace [6]; MS-Celeb-1M [7] and its cleaned versions (MS1MV2/V3); VGGFace2 [8]; Glint360K; WebFace260M and its cleaned WebFace42M [9] |
| Training, synthetic | SynFace [34], DigiFace-1M [35], DCFace [36], IDiff-Face [37], HyperFace [39], Vec2Face [40], VFace10K/100K/300K [42] |
| Pair verification | LFW [3], CFP-FP [19], AgeDB-30 [20], CALFW [21], CPLFW |
| Templates, low FAR | IJB-B [17], IJB-C [18] |
| Hard conditions | TinyFace [22], IJB-S [57], BRIAR [58], MFR-Ongoing [27] |
| Fairness | RFW [75], BFW [76] |
| MLLM evaluation | FaceXBench [52], Face-Human-Bench [53], MLLM verification benchmark [50] |

### Open problems

- **Synthetic data without leakage or new blind spots.** Generators trained on real faces can reproduce real identities [78]. Theory now links the number of distinguishable synthetic identities to spherical-code capacity [79]. In one study, most synthetic training sets could not tell twins apart and gave more biased models than real data [42]; a large review finds limited inherited bias [48], and generators are now debiased explicitly [80]. Whether synthetic faces can also replace real test sets is open [81].
- **Identity in generalist models.** Foundation models and MLLMs still trail FR networks where high precision is needed [30, 50]. The open questions are how to add identity precision without adding identity leakage, and how to make models forget a person on request [55, 82].
- **Unconstrained capture.** Very low resolution, long range, occlusion and video remain far below frontal-photo accuracy [22, 58].
- **Calibration and fairness.** Still open: per-group thresholds, valid uncertainty for reported metrics, and bias that shifts when the backbone is a foundation model or the training data are synthetic [30, 42, 72].
- **Benchmark validity.** LFW-style benchmarks are saturated, and even LFW contains mislabelled images [48]. Consented, harder, open-set protocols are scarce.

### ICLR versus vision venues

Most FR methods, datasets and competitions appear at CVPR, ICCV, ECCV and WACV, at biometrics venues (IJCB, FG) and in journals (TPAMI, TIFS, T-BIOM). ICLR receives few FR-first papers. Those it accepts frame recognition as a learning problem: embedding geometry and margins (SphereFace2 [15]; an intra-class incoherence constraint, an ICLR 2024 spotlight [83]), statistics of similarity scores [72], synthetic dataset generation [39–41], clustering as structure learning [65], and identity unlearning in VLMs [55].

At ICLR, FR more often appears in two other roles: as a motivating application or passing example in robustness, backdoor, neural-collapse and privacy papers, and as an evaluator inside identity-preserving generation and talking-head papers. Title-and-abstract rules must therefore separate FR as the main task from FR as a mention, a tool or a threat model. ICLR 2027 submissions point to synthetic data, foundation-model adaptation, privacy-preserving verification and identity unlearning. The last two sit on the boundary with the security, privacy and fairness area. Few loss-only or backbone-only FR papers are accepted at ICLR.

## Area 2. Facial analysis & understanding

### What the area studies

Facial analysis asks what a face shows apart from whose face it is. Where is it, and what is its structure (detection, landmarks, parsing, 3D shape)? What is it doing (expressions, facial action units, micro-expressions, gaze, head pose)? What does it suggest about the person (appearance attributes, apparent age, perceived demographics, physiological signals)? And is the image good enough to support any of these answers (quality assessment, restoration)? Since 2024 one more question runs through all of them: can a general multimodal large language model (MLLM) answer them in language, and when does it still need a specialist model or tool?

The neighbouring areas share tools but not goals. Identity belongs to face recognition (Area 1). Synthesis, editing, talking heads and avatars belong to Area 3, although they reuse the same landmarks, 3D morphable models and action units as control signals. Forgery detection is Area 4, and anti-spoofing and demographic bias are Area 5.

### Sub-directions

| ID | Direction | One-sentence definition |
|---|---|---|
| FA1 | Detection, alignment & parsing | Localising faces, facial landmarks or keypoints, and pixel-level facial regions (skin, eyes, hair, accessories) in images and video. |
| FA2 | 3D face reconstruction & tracking | Recovering the 3D shape, expression and pose of a face from monocular images or video, usually as parameters of a morphable model such as FLAME or as dense geometry. |
| FA3 | Expression, affect & facial behaviour | Recognising and describing facial expressions, action units, micro-expressions and valence–arousal, plus face-derived health signals such as pain cues or remote photoplethysmography. |
| FA4 | Attributes, age & demographics | Predicting appearance attributes, apparent age and perceived gender or ethnicity from face images. |
| FA5 | Gaze & head pose | Estimating where the eyes point, what a person is looking at, and the 3D orientation of the head. |
| FA6 | Restoration, super-resolution & quality | Recovering high-quality faces from degraded inputs and scoring how usable a face image is for downstream tasks. |
| FA7 | Generalist face models & MLLM face understanding | Single models or language interfaces that cover many face tasks: face foundation representations, multi-task transformers, face VQA benchmarks, face-specialised MLLMs and their instruction, reasoning and tool-use data. |

### History and current state of the art

**From one pipeline per task to shared backbones.** Until about 2022 every sub-task had its own architecture and benchmark: single-stage detectors such as RetinaFace [84] and the compute-aware SCRFD, an ICLR 2022 paper [85], scored on WIDER FACE [86]; heatmap landmark detectors on WFLW [87, 88]; parsers on CelebAMask-HQ and LaPa [89, 90]. Pre-training then took over. FaRL learned face representations from image–text pairs plus masked image modelling [29], MARLIN applied masked autoencoding to facial video [91], and generalist models trained one network on many face datasets: 13 for Faceptor [92], ten datasets and ten tasks for FaceXFormer [93]. Human-centric models pre-trained on 300 million human images [94] and frozen generic encoders such as DINOv2 [95] are now ordinary backbones, and rendered synthetic faces alone can train landmark and parsing models [96]. Task papers now target what is left: rare parsing classes such as accessories [97] and one landmark model across datasets with different point definitions [98].

**3D faces: from parameter regression to neural and foundation priors.** Monocular reconstruction long meant regressing the parameters of a morphable model [99], often FLAME [100], evaluated on the NoW benchmark [101] and refined for detail and emotion by DECA and EMOCA [102, 103]. Since 2024 the focus is expression fidelity and generalisation. SMIRK (CVPR 2024) and TEASER (ICLR 2025) supervise expressions through a neural renderer [104, 105]. Pixel3DMM (ICLR 2026) uses DINO-based transformers to predict per-pixel normals and UV coordinates that constrain FLAME fitting, and reports more than 15% better geometry on posed expressions [106]. KaoLRM repurposes a pre-trained large reconstruction model [107]. Multi-view head captures such as NeRSemble supply dense ground truth [108].

**Affect: from categories to language and reasoning.** The supervised era rested on in-the-wild image datasets (AffectNet, RAF-DB [109, 110]), video datasets (DFEW, FERV39k, MAFW [111–113]), multi-task Aff-Wild2 [114], and action-unit corpora such as BP4D and DISFA with relational AU models [115–117]; surveys cover static, dynamic and micro-expression recognition [118–121]. CLIP-style vision–language models [122] then brought text prompts and zero-shot recognition to expressions [123, 124]. From late 2023 MLLMs arrived. GPT-4V, tested zero-shot on 21 emotion datasets, could not recognise micro-expressions [125]; instruction-tuned affect models followed: EmoLA, Emotion-LLaMA, AffectGPT and FEALLM [126–130]. In 2025–2026 the frontier moved to reinforcement learning with verifiable rewards, as in R1-Omni and UniFER-7B with its 360K-sample RL set [131, 132], and to agents that call face detection, alignment and zoom tools before answering [133]. Benchmarks now test reasoning and hallucination, not only accuracy: the best of 20 MLLMs reaches a 39.3% recognition score on MME-Emotion [134], and EmotionHallucer measures emotion hallucinations [135]. Even the micro-expression challenge added a visual-question-answering track in 2025 [136].

**Attributes and age: general models catch up on coarse labels.** CelebA's attributes, FairFace's balanced demographics and UTKFace remain the standard data [137–139]. A unified age-estimation benchmark found that differences between published methods were negligible next to alignment, resolution, backbone and pre-training data [140]. General MLLMs are now competitive on age: a fine-tuned ShareGPT4V beat the specialist MiVOLO [141, 142], and a 2026 preprint reports a mean absolute error of 5.65 years for zero-shot vision–language models against 9.88 for non-LLM models across eight datasets [143].

**Gaze and head pose: pre-training for generalisation.** Gaze datasets grew from laptop users to extreme head poses and 360° views [144–147], and head pose moved to full-range 6D rotation regression [148]. The 2025 shift mirrors the rest of the area: self-supervised pre-training on large in-the-wild face collections for cross-domain gaze (UniGaze [149]) and a frozen DINOv2 encoder with a light decoder for gaze-target estimation (Gaze-LLE [150]).

**Restoration and quality: a succession of generative priors.** Blind face restoration has followed the generative field: GAN priors (GFPGAN [151]), learned codebooks (CodeFormer; DAEFR, ICLR 2024 [152, 153]), diffusion priors (DiffBIR [154]), and now faster or better-founded variants: one-step diffusion (OSDFace [155]), latent consistency models (InterLCM, ICLR 2025 [156]) and posterior-mean rectified flow (PMRF, ICLR 2025 [157]); see the survey [158]. Because generative priors can invent attributes or even identity, text, reference-image and identity guidance are being added [159]. Face image quality assessment moved from recognition utility [70, 71] to compute-capped challenge models [160] and zero-shot vision–language judges that also explain their scores [161].

**MLLM face understanding: benchmarks first, then specialists.** Three 2025 benchmarks defined the sub-field. FaceXBench has 5,000 questions drawn from 25 public datasets and a new tool-use set, covers 14 tasks and tested 28 MLLMs [52]. FaceBench has 49,919 evaluation and 23,841 training VQA pairs over more than 210 attributes [162]. Face-Human-Bench also asks which abilities still need specialist models [53], and Human-MME extends evaluation to human-centric scenes [163]. FaceXBench and FaceBench both find large room for improvement in current MLLMs. Face-specialised MLLMs respond with face data and face-aware inputs: Face-LLaVA uses a 1M-sample instruction set and face-region cross-attention [164]; FaceLLM trains on ChatGPT-generated questions about FairFace images [165]; FaceInsight adds segmentation maps as an input [166]; FaVChat handles video with data-efficient GRPO [167]; UniF²ace unifies face understanding and generation [168]. FaceCaption-15M supplies face–text pre-training pairs [169].

### Key datasets and benchmarks

| Direction | Datasets and benchmarks |
|---|---|
| FA1 | WIDER FACE [86]; WFLW [87]; 300W-LP and AFLW2000-3D [170]; CelebAMask-HQ, LaPa [89, 90] |
| FA2 | NoW [101]; NeRSemble multi-view heads [108]; the Pixel3DMM single-image benchmark [106] |
| FA3 | AffectNet, RAF-DB, Aff-Wild2 [109, 110, 114]; DFEW, FERV39k, MAFW [111–113]; BP4D, DISFA [115, 116]; CASME II [171]; MEGC 2025 [136]; MLLM benchmarks MME-Emotion, EmotionHallucer [134, 135] |
| FA4 | CelebA, FairFace, UTKFace [137–139]; a unified age protocol [140] |
| FA5 | MPIIGaze, ETH-XGaze, Gaze360 [144–146]; 300W-LP / AFLW2000-3D for head pose [170] |
| FA6 | Synthetic and real-world blind-restoration test sets catalogued in [158]; VQualA 2025 face quality [160] |
| FA7 | FaceXBench, FaceBench, Face-Human-Bench, Human-MME [52, 53, 162, 163] |

### Open problems

1. **Pixel-level perception in language models.** MLLMs approach specialists on coarse, label-like questions such as apparent age or expression category [132, 142], but trail on subtle and fine-grained signals: GPT-4V could not recognise micro-expressions [125], MLLMs remain far from satisfactory on fine-grained attributes [162], and Face-Human-Bench lists abilities where specialist models still win [53]. Current answers are face-aware encoders [164, 166] and tool use [133]. Whether language-level reasoning improves perception, or only explains it afterwards, is open.
2. **What the labels mean.** Facial movements are not reliable readouts of felt emotion across people, cultures and situations [172]. Since February 2025 the EU AI Act has prohibited AI systems that infer emotions in workplaces and education institutions, except for medical or safety reasons [173]. Work that describes facial behaviour (action units, expressions) separately from inferring inner states, and that names its use case, will age better.
3. **Evaluation hygiene.** Inconsistent protocols can inflate apparent progress [140]. MLLM benchmarks are built from public face datasets that may already sit in pre-training data, and free-form answers need robust scoring.
4. **Faithfulness.** MLLMs hallucinate emotions [135], and generative restoration can invent attributes or identity [159], which matters whenever restored faces are used as evidence.
5. **Data provenance and coverage.** Most face data is scraped from the web, with unclear consent and uneven demographics [138]; synthetic data is a partial answer [96].
6. **Efficiency.** Deployment pressure shows in one-step restoration [155] and compute-capped quality models [160].

### What to expect at ICLR versus vision venues

Most facial-analysis research appears at CVPR, ICCV, ECCV, WACV, FG and ACM Multimedia and in journals such as IEEE TPAMI, IEEE Transactions on Affective Computing and T-BIOM, as the reference list shows. ICLR sees a thin slice, selected for a machine-learning angle. Accepted ICLR examples include new generative priors and solvers for restoration (DAEFR in 2024; PMRF, InterLCM and the guided-diffusion MGFR in 2025 [153, 156, 157, 159]); representation learning for 3D faces (TEASER, Pixel3DMM [105, 106]); spotting, weak supervision, adaptation and representation learning for expressions and micro-expressions [174–177]; and, from 2026, MLLM benchmarks and unified models (MME-Emotion, EmotionHallucer, Human-MME, UniF²ace [134, 135, 163, 168]).

Four patterns matter for reading ICLR trends. First, face datasets often serve as generic benchmarks: CelebA attributes for fairness and spurious correlations, FFHQ and CelebA-HQ for generative modelling, facial-age datasets for ordinal or imbalanced regression; these are not facial-analysis papers. Second, "emotion recognition" at ICLR is mostly EEG, speech or text, not faces. Third, facial-analysis words appear as control signals in talking-head and avatar generation, which belongs to Area 3. Fourth, affective MLLM papers (multimodal emotion recognition and reasoning) are growing quickly but rarely name the face as the evidence channel, so most count as related rather than core. The ICLR-flavoured trends to watch are benchmark papers, reinforcement-learning and preference post-training, unified understanding-and-generation models, and agentic tool use.

## Area 3. Face generation, editing & avatars

### What the area studies

This area covers methods that synthesize or alter a person's face or head: generating new images or videos of a specific person, animating a still portrait from speech or from another person's motion, replacing or editing identity and attributes, and building 3D/4D head models that can be re-posed and rendered. Inputs are usually one or a few reference photos, a short video or a multi-view capture. Driving signals are speech audio, a driving video, landmarks or morphable-model parameters such as FLAME [100], or text. Methods are judged on realism, identity preservation, temporal stability, audio–lip synchronization, controllability and speed. The same models produce deepfakes, so the area is the generative counterpart of forensics (area 4) and of protection against unauthorized editing (area 5). Face restoration and super-resolution belong to facial analysis (area 2), and generating synthetic identities to train face recognition sits on the boundary with area 1 [38, 40]. Recent surveys cover talking heads [178–181], human motion video [182], personalization [183, 184], StyleGAN-era generation and editing [185], face swapping [186], deepfake generation [187] and 3D human avatars [188].

### Sub-directions

| id | Direction | One-sentence definition |
|---|---|---|
| gen.talk | Talking heads & lip sync | Make a face video whose mouth, expression and head motion follow speech, including lip-sync dubbing of existing video, speech-driven 3D facial animation and listening or dyadic heads. |
| gen.reenact | Portrait animation & face reenactment | Transfer expression and head pose from a driving video or motion code onto a source portrait, usually one-shot and across identities. |
| gen.swap | Face swapping | Replace the identity in a target image or video with a source identity while keeping pose, expression, lighting and background. |
| gen.edit | Face editing | Change chosen attributes of a real face (expression, age, hair, makeup, lighting, accessories) through latent, text or geometric control while keeping the identity. |
| gen.idgen | Identity-preserving generation | Generate new images or videos of a particular person from one or a few reference photos without per-person fine-tuning, for one or several people. |
| gen.avatar3d | 3D/4D head avatars | Build animatable 3D head models (morphable mesh, NeRF, 3D Gaussians) from multi-view capture, monocular video or a single image, including 3D-aware face GANs. |

Adjacent topics, normally "related" rather than "core" for this project: full-body human animation [189, 190], joint audio–video generation of speaking people, and generic subject-driven personalization in which people are one category among objects and animals [191].

### History and current state of the art

**GAN and warping era (2017–2022).** StyleGAN with FFHQ [192] and CelebA-HQ [193] made photorealistic faces the standard showcase of generative modelling. Editing moved attributes along latent directions [194] or followed text [195]. Reenactment warped the source image with learned motion fields (FOMM [196], face-vid2vid [197], MegaPortraits [198]). Face swapping injected a face-recognition embedding such as ArcFace [12] into a generator (FaceShifter [199], SimSwap [200]). Wav2Lip made in-the-wild lip sync work with a pretrained lip-sync expert [201] derived from SyncNet [202]. Many talking-head systems routed audio through 3D morphable-model coefficients (SadTalker [203]) or animated meshes directly (FaceFormer [204]). NeRF [205] brought person-specific radiance-field heads (NeRFace [206], AD-NeRF [207], GeneFace [208]), and 3D-aware GANs added camera control [209, 210].

**Shift 1, 2023–2024: diffusion replaces GANs.** Latent diffusion [211] turned identity transfer into personalization: first per-subject optimization [212, 213], then image-prompt adapters [214] and tuning-free face methods conditioned on identity embeddings (PhotoMaker [215], InstantID [56], PuLID [216], Arc2Face [38]). Talking heads went end-to-end: EMO maps audio to video without 3D or landmark intermediates [217], Loopy conditions on audio alone with long-term motion context [218], and Hallo2 reaches long-duration 4K output [219]. VASA-1 generates facial dynamics in a learned latent space and streams 512×512 video at up to 40 FPS [220]. GAIA removed hand-designed motion priors [221] and Real3D-Portrait added one-shot 3D reconstruction [222]. Diffusion also reached lip-sync dubbing [223], face swapping [224] and multimodal face editing [225], and speech-driven 3D facial animation moved from transformer regression to diffusion transformers with action-unit control [204, 226]. Warping did not disappear: LivePortrait scaled implicit keypoints to about 69 million training frames and remains a fast baseline [227], while diffusion reenactment targeted identity leakage and subtle expressions [228, 229].

**Shift 2, 2023–2026: from NeRF to Gaussians, then to feed-forward avatars.** 3D Gaussian splatting [230] made photorealistic heads render in real time. Gaussians were rigged to FLAME (GaussianAvatars [231]), deformed dynamically from multi-view capture [232] or driven by audio [233]; multi-view datasets such as NeRSemble [108] supply the training data. Per-person optimization is now giving way to models that output an animatable head in one forward pass from one or a few images [234–237], with multi-view diffusion as a prior when inputs are sparse [238].

**Shift 3, 2024–2026: video diffusion transformers become the backbone.** Diffusion transformers [239] trained with flow matching [240], released as video foundation models such as HunyuanVideo [241] and Wan [242], replaced U-Nets. Portrait animation was rebuilt on such a backbone [243] and extended from the face to half and full bodies (CyberHost [244]; OmniHuman-1, which scales a DiT with mixed motion conditions [190]), to multi-person conversations [245] and to whole-body video dubbing [246]. Identity-preserving video followed [247–249], as did DiT-based identity-preserving image generation [250], diffusion video face swapping [251–253] and instruction-based face editing in which a vision–language model predicts target landmarks [254]. A shared failure mode, "copy-paste" of the reference face, pushed the field toward cross-paired training data [191, 255]. Multimodal LLMs now also plan the semantics of motion for the generator [256].

**Shift 4, 2025–2026: real time, streaming and interaction.** Bidirectional video diffusion is distilled into causal, few-step autoregressive students that can stream without a length limit: TalkingMachines adapts an 18B-parameter image-to-video DiT [257], StreamAvatar adds listening behaviour and gestures [258], and AvatarForcing reports 34 ms per frame with a 1.3B-parameter one-step student [259]. Dyadic models switch between speaking and listening [260], supported by conversation-scale data [261]. Distillation also makes editing interactive: InstantPortrait edits a portrait in a single diffusion step [262]. Speech and face video are increasingly generated together instead of one conditioning the other [263–265].

**Evaluation practice.** Papers still report FID and FVD [266, 267], identity cosine similarity from a face-recognition network [12], SyncNet confidence and distance for lip sync [201, 202], and small user studies. Each of these is contested. THEval scores 17 models on 85,000 generated videos along quality, naturalness and synchronization, and finds that most models handle lip sync but struggle with expressiveness and artifact-free detail [268]. A 2026 face-swapping survey attributes inconsistent conclusions to missing standard datasets and protocols and adds a demographically balanced benchmark [186]. Subject-to-video evaluation now scores identity fidelity separately from global video quality [269], and copy-paste and identity confusion are now reported explicitly [255, 270].

### Datasets and benchmarks

- Still faces: FFHQ [192], CelebA and CelebA-HQ [137, 193].
- Talking and portrait video: VoxCeleb2 [271], LRS3 [272], HDTF [273], MEAD with emotion labels [274], CelebV-HQ [275], CelebV-Text [276], and SpeakerVid-5M for dyadic interaction [261].
- Multi-view heads: NeRSemble [108].
- Identity and subject consistency: OpenS2V-Nexus [269], Phantom-Data [191], MultiID-2M [255]; face swapping: the CASIA benchmark [186].

### Open problems

1. Long-horizon identity and motion consistency. Appearance drifts over minutes of video, and in multi-person scenes audio, identity and role must stay bound to the right person [219, 245, 270].
2. Real-time generation without drift. Causal few-step students accumulate errors over long rollouts, and latency budgets leave little room for quality fixes [258, 259].
3. Identity fidelity versus editability. Strong identity conditioning invites copy-paste of the reference pose and expression and weakens prompt following [250, 255].
4. Semantic and interactive behaviour. Motion should follow meaning, emotion and turn-taking, not only phonemes [256, 260].
5. 3D completeness from one image. The back of the head, hair, mouth interior and accessories are unobserved and must come from learned priors [210, 235, 236].
6. Evaluation that tracks human judgement. Automatic metrics disagree with viewers, protocols differ between papers, and test sets are rarely balanced across demographics [186, 268].
7. Consent and misuse. Training sets are drawn from celebrity and web video, and every improvement in realism also improves deepfakes. Protective perturbations [277] and detection [187] are the counterweights.

### What to expect at ICLR versus vision venues

Most of the area is published at CVPR, ICCV, ECCV, SIGGRAPH and ACM Multimedia, including most of the 3D-avatar and face-swapping work cited above. ICLR receives the part framed as generative modelling: GeneFace [208] in 2023; Real3D-Portrait (spotlight) [222] and GAIA [221] in 2024; Loopy and CyberHost (both orals) [218, 244], Hallo2 [219], X-NeMo [229] and DAWN [278] in 2025, together with 3D talking-face animation with action-unit control [226], one-step portrait editing by distillation [262] and synthetic face datasets for recognition training [40]; and in 2026 OmniHuman-1.5 (oral, titled "Instilling an Active Mind in Avatars via Cognitive Simulation" at ICLR) [256], MAGREF [249], Phantom-Data [191], WithAnyone [255], LaTo [254], FastGHA [237] and SpeakerVid-5M [261]. Widely used systems also sit among rejected or withdrawn ICLR submissions (InfiniteTalk [246] was withdrawn and Ovi [263] rejected in 2026), so acceptance is a noisy signal of impact. At ICLR one should expect long-video and streaming diffusion, distillation, data-centric work on identity consistency, MLLM-guided generation and joint audio–video models, and fewer graphics-heavy avatar papers. One should also expect many papers that use CelebA-HQ or FFHQ only as generic generative-modelling benchmarks; this project labels those excluded.

## Area 4. Deepfake & synthetic-media forensics

### What the area studies

Media forensics asks whether an image, video or recording is authentic and, if not, what was changed, where, by which kind of generator, and on what evidence. The field grew out of face-swap "deepfake" videos in 2018–2019 and the benchmarks built for them [279, 280]. Since 2022 its centre of gravity has moved to *any* AI-generated or AI-edited media: photorealistic text-to-image output, generated video, cloned voices and multimodal posts, much of it without a face [187, 281, 282]. On this site a paper is **core** when detecting, localizing, attributing or explaining deepfakes or synthetic media is its main task or main evaluation domain. Watermarking and provenance of generated media, and localization of conventional (non-AI) image edits, are **related**. Detection of machine-generated *text* alone is **excluded**.

### Sub-directions

| ID | Direction | Definition |
|---|---|---|
| F1 | Face deepfake detection | Decide whether face images or videos are real or manipulated (face swap, reenactment, lip-sync, attribute editing, entire-face synthesis), with the emphasis on generalizing across datasets and manipulation methods. |
| F2 | AI-generated image and video detection | Generator-agnostic ("universal") detection of fully synthetic images and videos from GAN, diffusion, autoregressive and commercial generators, including generators never seen in training. |
| F3 | Manipulation localization and grounding | Find *where* content was altered: pixel masks for spliced, inpainted or instruction-edited images, time segments in video or audio, and the manipulated parts of image–text pairs. |
| F4 | Audio and audio-visual deepfakes | Detect synthetic or converted speech (spoofing countermeasures) and mismatches between voice and face in talking videos. |
| F5 | Source attribution and fingerprinting | Identify which generator, model family or codec produced a fake, including unseen (open-set) sources and reverse engineering of model properties. |
| F6 | Explainable and MLLM-based forensics | Use multimodal large language models (MLLMs) to give a verdict plus a grounded, readable rationale; increasingly trained with reinforcement learning or run as tool-using agents. |
| F7 | Robustness and real-world evaluation | Stress-test detectors against laundering (compression, resizing), adversarial evasion, demographic bias and in-the-wild media, and build the benchmarks that measure this. |

### History and state of the art

**Face-swap era (2019–2022).** FaceForensics++ [280], with four manipulation methods at several compression levels, became the standard training set, joined by Celeb-DF [283] and the DFDC dataset [284]. Frame classifiers did well on the manipulations they were trained on but failed on unseen ones, so research turned to generic traces: blending boundaries (Face X-ray [285]), frequency statistics (F3-Net [286]), mouth-motion semantics learned from lip reading (LipForensics [287]), synthetic training fakes made by self-blending real images [288], and separating common from method-specific forgery features (UCF [289]). DeepfakeBench [290] standardized the "train on FF++, test elsewhere" protocol. DF40 [291] then argued that the protocol itself is outdated, because FF++ forgeries are old and today's deepfakes mix face manipulation with entire-image synthesis.

**Universal detectors (2020–2024).** A classifier trained only on ProGAN images, with careful augmentation, generalized to other CNN generators [292], and GAN "fingerprints" supported attribution [293, 294]. GAN-trained detectors transferred poorly to diffusion images, especially after social-network compression and resizing [295]. Responses included reconstruction-error features (DIRE [296]; the training-free AEROBLADE [297]), up-sampling traces (NPR [298]) and, most influential, frozen foundation features: nearest-neighbour or linear probing on CLIP features generalized to unseen diffusion and autoregressive models (UnivFD [299]). GenImage [300], with over a million image pairs, became the default benchmark.

**Five shifts, 2023–2026.**

1. *Backbones and data scale.* The default detector is now a pretrained vision or vision–language backbone with light adaptation: adapters on a frozen ViT [301], or tuning only the minor singular components so pretrained knowledge is kept (Effort [302]). Data became the main lever. Community Forensics samples 2.7M images from 4,803 generators [303]; ScaleDF reports power-law error decay as real domains and forgery methods are added [304]; aligned real/fake pairs stop detectors keying on content, resolution or file format [305]. Yet pooling ever more sources can turn "benefit" into "conflict" [306].
2. *New generative paradigms.* Detection moved from GAN faces to commercial text-to-image, autoregressive and video generators. AI-generated video now has million-scale benchmarks (GenVideo [307]; GenVidBench [308]), and a 2026 survey reframes video detection as checking factual and physical fidelity rather than low-level artifacts [309]. Instruction-based editors make small, semantically plausible edits, which blurs "fully synthetic" and "locally manipulated": ManipBench holds over 450K images from 25 editing models [310], extending earlier localization work (TruFor [311]; HiFi-Net [312]).
3. *MLLMs as forensic analysts.* Early studies probed whether general MLLMs can spot fakes with prompting alone [313], framed detection as visual question answering [314], and benchmarked explanations (FakeBench [315]; LOKI [316]). By 2025, instruction-tuned forensic MLLMs returned a verdict, a rationale and often a manipulation mask (FakeShield [317]; SIDA [318]; FakeVLM [319]; LEGION [320]; AIGI-Holmes [321]). In 2025–2026 reasoning became trained, not only prompted: VidGuard-R1 applies GRPO to video [322], Veritas teaches "planning" and "self-reflection" reasoning patterns (an ICLR 2026 oral) [323], and multi-agent systems combine expert agents with a judge [324]. A survey now splits the field into non-MLLM and MLLM detectors [325].
4. *Speech and audio-visual fakes.* The ASVspoof series moved from studio-quality data [326] to compressed speech posted online [327] and then to crowdsourced data from about 2,000 speakers with 32 attack algorithms, some optimized against surrogate detectors [328]. Graph-attention models (AASIST [329]) and self-supervised front-ends such as wav2vec 2.0 [330] are the standard baselines, but detectors degrade badly on real-world recordings [331]. New threats include speech from codec-based audio language models [332], partially spoofed utterances [333] and the need to trace the source generator [334]; two surveys cover the area [335, 336]. Audio-visual work moved from FakeAVCeleb [337] to temporal localization of short manipulated segments (LAV-DF [338]; AV-Deepfake1M, over 1M videos [339]) and to anomaly detectors trained only on real videos [340].
5. *Evaluation practice.* Reported numbers moved from in-dataset AUC to cross-generator, cross-dataset and degraded-input protocols. A sanity check found that almost all tested detectors label hard AI images as real (Chameleon [341]); AIGIBench tests 11 detectors on 23 fake subsets plus social-media images [342]; on deepfakes that circulated in 2024, open-source detectors lose about 45–50% AUC relative to academic benchmarks [343]. Adversarial evasion [344], fundamental limits of watermark- and classifier-based detectors [345], and demographic unfairness whose fixes do not carry over across domains [346] are now standard concerns.

### Key datasets and benchmarks

| Modality | Datasets and benchmarks |
|---|---|
| Face video and images | FaceForensics++ [280], Celeb-DF [283], DFDC [284], DeepfakeBench [290], DF40 [291] |
| AI-generated images | GenImage [300], Chameleon [341], Community Forensics [303], AIGIBench [342] |
| AI-generated video | GenVideo [307], GenVidBench [308] |
| Edits and localization | ManipBench [310], SID-Set [318], DGM4 for image–text pairs [347], MMFakeBench [348] |
| Speech | ASVspoof 2019, 2021 and 5 [326–328], In-the-Wild [331], Codecfake [332], PartialSpoof [333] |
| Audio-visual | FakeAVCeleb [337], LAV-DF [338], AV-Deepfake1M [339] |
| MLLM evaluation | FakeBench [315], LOKI [316] |
| In the wild | Deepfake-Eval-2024: video, audio and images [343] |

### Open problems

- **Generalization that survives deployment.** Strong cross-dataset results still collapse on new generators and on media circulating online [282, 342, 343]. Static benchmarks age within months, so living benchmarks and continual updating are needed.
- **What counts as fake.** Local, semantically plausible AI edits and partial fakes in audio and video need localization and a judgement about meaning, not a single real/fake bit [310, 333, 339].
- **Faithful explanations.** MLLM rationales can be fluent yet ungrounded, and there is no agreed metric for whether an explanation points at real evidence [315, 316].
- **Laundering and adversaries.** Compression, resizing and re-recording erase low-level traces, and adaptive attacks evade both classifiers and watermarks [295, 344, 345].
- **Attribution and provenance.** Attribution works for generators seen in training [293, 349], but tracing unseen generators and codecs is still open [334]. Proactive watermarks for images and voices [350–352] complement passive detection rather than replace it.
- **Fairness and calibration.** Error rates differ across demographic groups [346], and thresholds tuned on balanced benchmarks need recalibration for real-world base rates.

### ICLR versus vision venues

Most deepfake-detection papers appear at CVPR, ICCV, ECCV and ACM Multimedia, in IEEE TIFS and TPAMI, and, for speech, at Interspeech, ICASSP and IEEE/ACM TASLP. ICLR is a smaller slice with a different profile. Its accepted forensics papers lean toward (i) analysis and theory, such as the limits of AI-image detectors [345] and dataset alignment [305]; (ii) benchmarks and sanity checks for universal or multimodal detection [316, 341, 348]; and (iii) MLLM detectors that explain their verdicts or are trained to reason with reinforcement learning [317, 322, 323]. Expect face-specific architectures and new face-swap datasets to be rarer at ICLR than at vision venues, and universal AI-generated-content detection, MLLM post-training, data scaling and evaluation methodology to be over-represented. Two keyword confounds matter for this site: ICLR has many machine-generated-text detectors and LLM-watermarking papers (excluded or related here), and generation papers often mention deepfakes only as a motivation or risk.

**Testable expectations for ICLR 2024→2027** (hypotheses that the main page's trend charts can confirm or refute): the area's share of all submissions rises each year; non-face AI-generated image and video detection grows faster than face-forgery detection; MLLM-based, explanation-producing detectors go from rare in 2024 to a sizeable fraction in 2027; RL-trained (GRPO) and agentic detectors appear only from 2026; AI-generated video and speech deepfake detection grow faster than image-only work; and localization of AI edits grows.

## Area 5. Face security, privacy & fairness

### What the area studies

A face is a credential, a piece of personal data and a demographic signal at the same time. This area studies how each role fails: attacks that fool face systems (spoofs, morphs, adversarial and poisoned inputs), systems and generators that expose people (re-identification, template leakage, unwanted editing or personalization), and systems that serve some groups worse than others. Papers are defined by a threat model or a harm rather than by a task, so the area cuts across the other four: an anti-spoofing detector is a facial-analysis model, a protective perturbation attacks a generator, and fairness audits apply to recognizers, spoof detectors and deepfake detectors alike.

### Sub-directions

| ID | Direction | Definition |
|---|---|---|
| sec-pad | Anti-spoofing & attack detection | Detect presentation attacks (print, replay, 3D mask, makeup), morphs and injected or digitally forged faces before a face system accepts them. |
| sec-adv | Adversarial & backdoor attacks | Craft digital or physical inputs, or poisoned training data, that make face recognizers or face-forensics models fail on purpose, and defend against them. |
| sec-priv | Privacy & identity leakage | Remove or hide identity (anonymization, anti-recognition cloaks, privacy-preserving recognition) and measure how much identity leaks from images, templates and multimodal models. |
| sec-protect | Protective perturbations | Perturb a person's photos in advance so that editing, deepfake or personalization models cannot reproduce the face. |
| sec-fair | Demographic bias & fairness | Measure and reduce performance gaps across demographic groups in recognition, anti-spoofing, deepfake detection and face analysis. |
| sec-consent | Consent, data ethics & unlearning | Govern where face data comes from and how an identity leaves a model: retracted scraped datasets, synthetic replacements, identity unlearning. |

### History and state of the art

#### Anti-spoofing and attack detection

Early detectors used hand-crafted texture and image-distortion cues on small datasets such as MSU-MFSD [353] and OULU-NPU [354]. Deep models added auxiliary depth and rPPG supervision [355] and searched central-difference convolutions [356]. The central question then became generalization: to unknown attack types [357] and to unseen domains, usually tested by holding out one of OULU-NPU, CASIA-FASD, Replay-Attack and MSU-MFSD [358–360]. Larger multi-modal datasets supported this [361–363]; Yu et al. survey the era [364].

Three shifts define 2023–2026. First, vision–language backbones: CLIP-based detectors guided by text prompts became a leading approach to cross-domain anti-spoofing [365, 366]. Second, scope: unified physical–digital detection asks one model to reject both physical spoofs and digital forgeries such as deepfakes [367–369]. Third, MLLMs: first as subjects of benchmarks [52, 53, 370], then as detectors that explain their verdicts, through supervised fine-tuning on spoof-aware captions and question answering [371, 372], chain-of-thought data [373] and GRPO-style reinforcement fine-tuning [374–376]. Foundation-model studies find attack-relevant information in general-purpose representations: zero-shot use is competitive on some protocols, and fine-tuning reaches state-of-the-art cross-dataset results [377–380]. Attacks changed too. Morphing, which lets two people share one passport photo [381], gained diffusion-generated variants that fool recognizers and are hard to detect [382, 383], prompting foundation-model and MLLM morph detectors [384, 385]. Remote identity checks now also face digital injection, such as deepfake video fed through a virtual camera [386, 387].

#### Adversarial and backdoor attacks

Physical attacks began with printed eyeglass frames for dodging and impersonation [388] and continued with adversarial hats, makeup and printed face masks [389–391]. Digital work targeted query-efficient black-box attacks [392] and transfer between recognizers [393], with benchmarks such as RobFR [394] and surveys of digital and physical attacks [395–397]. Latent diffusion now produces unrestricted, natural-looking adversarial faces [398], and recent work argues that perceptible but cheap attacks are the realistic threat to commercial systems [399]. Poisoning has a parallel history: an early targeted backdoor used face recognition as its testbed [400], and an ICLR 2024 spotlight planted backdoors in face-forgery detectors [401].

#### Privacy and identity leakage

Anonymization moved from GAN inpainting [402–404] and attribute-preserving latent optimization [405] to diffusion models [406–408], including training-free ones [409]; two surveys organize the field [410, 411]. Anti-recognition cloaks perturb photos before they are posted [412–414], later as natural-looking adversarial makeup made with GANs and diffusion models [415–418]. An ICLR 2022 paper showed that such cloaks fail against adaptive or future recognizers [419], and an SoK maps the design space [420]. On the system side, privacy-preserving recognition hides identity information in the frequency domain [421, 422], while inversion attacks reconstruct faces from templates; with diffusion priors they now succeed even against systems built to resist inversion [423–425]. Multimodal models opened a new channel: VLMs infer private attributes from photos [426], and new benchmarks test whether they recognize privacy-sensitive content and leak or link personal information [427, 428].

#### Protective perturbations

Proactive defenses began by disrupting GAN face-manipulation models [429–431]. Diffusion models moved the target to editing and personalization. PhotoGuard immunizes images against diffusion editing [432]; AdvDM, Mist and Glaze resist style mimicry [433–435]; Anti-DreamBooth, MetaCloak and SimAC aim to stop a model from learning a face from a few photos [277, 436, 437]; and an ICLR 2024 paper made protection cheaper by attacking the encoder with score distillation [438]. Two shifts followed in 2024–2026. Robustness: purification removes many protections [439], and an ICLR 2025 spotlight argues that such perturbations cannot reliably protect artists [440]. Moving targets: tuning-free, encoder-based identity customization (InstantID, PhotoMaker, IP-Adapter) needs feed-forward or dual-layer defenses [441, 442], and defenses now try to make edited portraits biometrically unrecognizable instead of blocking the edit [443]. Surveys and benchmarks compare methods under shared protocols [444–446].

#### Demographic bias and fairness

Gender Shades showed intersectional gaps in commercial gender classifiers [447], and NIST's demographic report measured differences in false matches and false non-matches across sex, age and race [74]. Balanced datasets followed [75, 76, 138, 448, 449], together with mitigation by adaptive margins [448], fairer architectures found by search [450] and synthetic-face experiments that isolate causes [451]; bias also extends beyond demographics [452]. Surveys cover biometrics [77], racial bias [453] and recent recognition fairness [454]. Fairness then reached forensics: deepfake detectors show demographic gaps [455], and fairness gained on one dataset does not carry over to unseen ones without dedicated methods [346, 456, 457]. MLLM face benchmarks now include a bias-and-fairness category [52], and ICLR 2024 contributed uncertainty estimates for fairness metrics in face recognition [72].

#### Consent, data ethics and identity unlearning

A study of papers citing LFW, MS-Celeb-1M and DukeMTMC found that derivative datasets and models carry ethical problems beyond a dataset's retraction [32], and a historical survey of face datasets shows how collection practices followed technology, politics and norms [458]. Synthetic identities are the main technical response: rendered faces [35], GAN identities [34], identity-conditioned diffusion [36–38] and three ICLR 2025 dataset generators [39–41], compared in a challenge [45] and reviewed in [47, 48]. Synthetic is not automatically private: generators trained on real faces leak real identities [78], and synthetic data can obscure consent [459]. The newest thread is the right to be forgotten: removing identities from recognizers [460] and from VLMs, benchmarked with fictitious faces at ICLR 2025 [55] and with fictitious individuals in text and images [461].

### Datasets, benchmarks and evaluation

| Direction | Datasets and benchmarks |
|---|---|
| Anti-spoofing | MSU-MFSD [353], OULU-NPU [354], SiW [355], SiW-M [357], CASIA-SURF [361], CeFA [362], CelebA-Spoof [363]; UniAttackData for unified attacks [367]; SHIELD [370] and FaceCoT [373] for MLLMs; face-attack tasks in FaceXBench [52] and Face-Human-Bench [53] |
| Morphing | diffusion morphs from MorDIFF [382] and DiM [383] |
| Adversarial | RobFR [394]; LFW and CelebA-HQ evaluations; commercial recognition APIs as black-box targets |
| Privacy | CelebA-HQ and FFHQ for anonymizers and cloaks; Multi-PA [427] and MultiPriv [428] for VLM privacy |
| Protective perturbations | CelebA-HQ and VGGFace2 identities in the Anti-DreamBooth protocol [277]; a shared benchmark [445] |
| Fairness | RFW [75], BUPT-Balancedface [448], FairFace [138], BFW [76], Casual Conversations [449], NIST demographic report [74], FACET [462]; bias-and-fairness questions in FaceXBench [52] |
| Synthetic data & unlearning | DigiFace-1M [35], DCFace [36], Vec2Face [40], HyperFace [39]; FRCSyn [45]; FIUBench [55], CLEAR [461] |

Metrics differ by direction: APCER, BPCER and ACER plus cross-dataset HTER and AUC for anti-spoofing [364]; attack or protection success at a fixed false-match rate for adversarial and privacy work; identity similarity and face-detection failure rate for protections [277]; group-wise error-rate gaps for fairness [454]. A recurring weakness is non-adaptive evaluation, where a defense is tested against one fixed recognizer or purifier [419, 440].

### Open problems

1. **Deployable generalization.** Unseen attack instruments, sensors and injected streams, judged at calibrated operating points rather than by in-domain AUC.
2. **Faithful explanations.** MLLM detectors write rationales, but whether those reflect the evidence actually used is rarely tested.
3. **Adaptive evaluation.** Cloaks, protections and anonymizers should be tested against purification, stronger recognizers and future generators.
4. **Moving targets.** Tuning-free customization, diffusion transformers and video or talking-head generators need protections that transfer across model families.
5. **Leakage accounting.** Anonymization, privacy-preserving recognition and synthetic data each claim privacy with different recognizers and metrics; a common re-identification benchmark is missing.
6. **Fairness coverage.** Demographic labels, intersectional groups, and fairness of spoof detectors, deepfake detectors and MLLM face tasks remain under-measured.
7. **Verifiable forgetting.** Identity unlearning needs audits showing that the identity is gone, not merely refused.

### What to expect at ICLR versus vision venues

Most anti-spoofing, morphing, adversarial-recognition, anonymization and demographic-bias papers appear at CVPR, ICCV and ECCV, at biometrics venues (FG, IJCB) and in journals (TIFS, TBIOM, TPAMI), usually with a dataset or a standard protocol. ICLR sees the area from the machine-learning side: protective perturbations and their failure modes [438, 440, 463, 464], anti-recognition cloaks and their limits [413, 419], backdoors in face-forgery detectors [401], uncertainty of fairness metrics [72], synthetic recognition data [39–41] and identity unlearning in VLMs [55]. Expect few anti-spoofing papers, many method-general papers that use faces as one evaluation domain (which matters for the core versus related label), and growth in diffusion- and MLLM-related work. Text matching will over-count: "face" as a verb, "spoofing" in speech or networks, "adversarial" in GAN training, "fair" in "fair comparison", and CelebA as a generic benchmark.

## How this survey was made and its limits

The five area sections were drafted by separate literature-survey passes, one per area, in December 2026, and then merged into this page with light editing. Every reference was checked to exist against at least one bibliographic source (arXiv, Crossref, Semantic Scholar, OpenAlex, the publisher or proceedings page), and its link was tested. References that appeared in more than one area were merged by arXiv id, DOI or normalised title, and all citations were renumbered.

**Limits.** This is a short, selective survey, not a systematic review: the reference lists favour influential and recent work and are not exhaustive, and the area boundaries are our own and overlap in places (for example, identity-preserving generation and identity-based deepfake detection). The drafting and checking were done with heavy help from AI agents, so individual summaries may contain errors even where the reference itself is real; please check the original papers before citing a claim. The survey contains no ICLR counts; all trend numbers on this site come from the [main page](index.html#overview) and its documented matching rules.

## References

[1] Kim, Jain and Liu (2026). 50 Years of Automated Face Recognition. IEEE TPAMI. https://doi.org/10.1109/TPAMI.2026.3664269

[2] Wang and Deng (2021). Deep Face Recognition: A Survey. Neurocomputing. https://doi.org/10.1016/j.neucom.2020.10.081

[3] Huang et al. (2008). Labeled Faces in the Wild: A Database for Studying Face Recognition in Unconstrained Environments. Workshop on Faces in Real-Life Images (ECCV 2008); UMass Amherst tech. report 07-49. https://inria.hal.science/inria-00321923

[4] Taigman et al. (2014). DeepFace: Closing the Gap to Human-Level Performance in Face Verification. CVPR. https://doi.org/10.1109/CVPR.2014.220

[5] Schroff, Kalenichenko and Philbin (2015). FaceNet: A Unified Embedding for Face Recognition and Clustering. CVPR. https://arxiv.org/abs/1503.03832

[6] Yi et al. (2014). Learning Face Representation from Scratch. arXiv (CASIA-WebFace). https://arxiv.org/abs/1411.7923

[7] Guo et al. (2016). MS-Celeb-1M: A Dataset and Benchmark for Large-Scale Face Recognition. ECCV. https://arxiv.org/abs/1607.08221

[8] Cao et al. (2018). VGGFace2: A Dataset for Recognising Faces across Pose and Age. IEEE FG. https://arxiv.org/abs/1710.08092

[9] Zhu et al. (2021). WebFace260M: A Benchmark Unveiling the Power of Million-Scale Deep Face Recognition. CVPR. https://arxiv.org/abs/2103.04098

[10] Liu et al. (2017). SphereFace: Deep Hypersphere Embedding for Face Recognition. CVPR. https://arxiv.org/abs/1704.08063

[11] Wang et al. (2018). CosFace: Large Margin Cosine Loss for Deep Face Recognition. CVPR. https://arxiv.org/abs/1801.09414

[12] Deng et al. (2019). ArcFace: Additive Angular Margin Loss for Deep Face Recognition. CVPR 2019; extended in IEEE TPAMI 2022. https://arxiv.org/abs/1801.07698

[13] Meng et al. (2021). MagFace: A Universal Representation for Face Recognition and Quality Assessment. CVPR. https://arxiv.org/abs/2103.06627

[14] Kim, Jain and Liu (2022). AdaFace: Quality Adaptive Margin for Face Recognition. CVPR. https://arxiv.org/abs/2204.00964

[15] Wen et al. (2022). SphereFace2: Binary Classification is All You Need for Deep Face Recognition. ICLR (spotlight). https://arxiv.org/abs/2108.01513

[16] An et al. (2022). Killing Two Birds with One Stone: Efficient and Robust Training of Face Recognition CNNs by Partial FC. CVPR. https://arxiv.org/abs/2203.15565

[17] Whitelam et al. (2017). IARPA Janus Benchmark-B Face Dataset. CVPR Workshops. https://doi.org/10.1109/CVPRW.2017.87

[18] Maze et al. (2018). IARPA Janus Benchmark - C: Face Dataset and Protocol. ICB. https://doi.org/10.1109/ICB2018.2018.00033

[19] Sengupta et al. (2016). Frontal to Profile Face Verification in the Wild. WACV. https://doi.org/10.1109/WACV.2016.7477558

[20] Moschoglou et al. (2017). AgeDB: The First Manually Collected, In-the-Wild Age Database. CVPR Workshops. https://doi.org/10.1109/CVPRW.2017.250

[21] Zheng, Deng and Hu (2017). Cross-Age LFW: A Database for Studying Cross-Age Face Recognition in Unconstrained Environments. arXiv. https://arxiv.org/abs/1708.08197

[22] Cheng, Zhu and Gong (2018). Low-Resolution Face Recognition. ACCV (LNCS 2019). https://arxiv.org/abs/1811.08965

[23] Dan et al. (2023). TransFace: Calibrating Transformer Training for Face Recognition from a Data-Centric Perspective. ICCV. https://openaccess.thecvf.com/content/ICCV2023/html/Dan_TransFace_Calibrating_Transformer_Training_for_Face_Recognition_from_a_Data-Centric_ICCV_2023_paper.html

[24] Kim et al. (2024). KeyPoint Relative Position Encoding for Face Recognition. CVPR. https://arxiv.org/abs/2403.14852

[25] Dan et al. (2024). TopoFR: A Closer Look at Topology Alignment on Face Recognition. NeurIPS. https://arxiv.org/abs/2410.10587

[26] You et al. (2025). LVFace: Progressive Cluster Optimization for Large Vision Models in Face Recognition. ICCV (highlight). https://openaccess.thecvf.com/content/ICCV2025/html/You_LVFace_Progressive_Cluster_Optimization_for_Large_Vision_Models_in_Face_ICCV_2025_paper.html

[27] Deng et al. (2021). Masked Face Recognition Challenge: The InsightFace Track Report. ICCV Workshops. https://arxiv.org/abs/2108.08191

[28] Sun et al. (2024). LAFS: Landmark-based Facial Self-supervised Learning for Face Recognition. CVPR. https://arxiv.org/abs/2403.08161

[29] Zheng et al. (2022). General Facial Representation Learning in a Visual-Linguistic Manner. CVPR. https://arxiv.org/abs/2112.03109

[30] Chettaoui, Damer and Boutros (2025). FRoundation: Are Foundation Models Ready for Face Recognition?. Image and Vision Computing. https://arxiv.org/abs/2410.23831

[31] Chettaoui et al. (2026). IJCB-AFMFR 2026: Competition on Adapting Foundation Models for Face Recognition Using Synthetic Training Data. IJCB. https://arxiv.org/abs/2607.24422

[32] Peng, Mathur and Narayanan (2021). Mitigating Dataset Harms Requires Stewardship: Lessons from 1000 Papers. NeurIPS Datasets and Benchmarks. https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/077e29b11be80ab57e1a2ecabb7da330-Abstract-round2.html

[33] European Parliament and Council of the EU (2024). Regulation (EU) 2024/1689 laying down harmonised rules on artificial intelligence (Artificial Intelligence Act), Article 5(1)(e). Official Journal of the European Union. https://eur-lex.europa.eu/eli/reg/2024/1689/oj

[34] Qiu et al. (2021). SynFace: Face Recognition with Synthetic Data. ICCV. https://arxiv.org/abs/2108.07960

[35] Bae et al. (2023). DigiFace-1M: 1 Million Digital Face Images for Face Recognition. WACV. https://arxiv.org/abs/2210.02579

[36] Kim et al. (2023). DCFace: Synthetic Face Generation with Dual Condition Diffusion Model. CVPR. https://arxiv.org/abs/2304.07060

[37] Boutros et al. (2023). IDiff-Face: Synthetic-based Face Recognition through Fizzy Identity-Conditioned Diffusion Models. ICCV. https://arxiv.org/abs/2308.04995

[38] Paraperas Papantoniou et al. (2024). Arc2Face: A Foundation Model for ID-Consistent Human Faces. ECCV (oral). https://arxiv.org/abs/2403.11641

[39] Otroshi Shahreza and Marcel (2025). HyperFace: Generating Synthetic Face Recognition Datasets by Exploring Face Embedding Hypersphere. ICLR. https://iclr.cc/virtual/2025/poster/31005

[40] Wu et al. (2025). Vec2Face: Scaling Face Dataset Generation with Loosely Constrained Vectors. ICLR. https://iclr.cc/virtual/2025/poster/29637

[41] Lin et al. (2025). UIFace: Unleashing Inherent Model Capabilities to Enhance Intra-Class Diversity in Synthetic Face Recognition. ICLR. https://iclr.cc/virtual/2025/poster/28176

[42] Wu et al. (2025). Vec2Face+ for Face Dataset Generation. arXiv. https://arxiv.org/abs/2507.17192

[43] Boutros et al. (2026). IDperturb: Enhancing Variation in Synthetic Face Generation via Angular Perturbations. CVPR. https://openaccess.thecvf.com/content/CVPR2026/html/Boutros_IDperturb_Enhancing_Variation_in_Synthetic_Face_Generation_via_Angular_Perturbations_CVPR_2026_paper.html

[44] Boutros et al. (2026). IDPrior: Decoupling Identity Generation from Facial Image Synthesis. arXiv (accepted at WACV 2027). https://arxiv.org/abs/2611.07941

[45] Melzi et al. (2024). FRCSyn Challenge at WACV 2024: Face Recognition Challenge in the Era of Synthetic Data. WACV Workshops. https://arxiv.org/abs/2311.10476

[46] Otroshi Shahreza et al. (2024). SDFR: Synthetic Data for Face Recognition Competition. IEEE FG. https://arxiv.org/abs/2404.04580

[47] Boutros et al. (2023). Synthetic Data for Face Recognition: Current State and Future Prospects. Image and Vision Computing. https://arxiv.org/abs/2305.01021

[48] Borsukiewicz et al. (2026). Beyond Real Faces: Synthetic Datasets Can Achieve Reliable Recognition Performance without Privacy Compromise. npj Artificial Intelligence. https://doi.org/10.1038/s44387-026-00115-0

[49] DeAndres-Tame et al. (2024). How Good is ChatGPT at Face Biometrics? A First Look into Recognition, Soft Biometrics, and Explainability. IEEE Access. https://doi.org/10.1109/ACCESS.2024.3370437

[50] Otroshi Shahreza and Marcel (2026). Benchmarking Multimodal Large Language Models for Face Recognition. ICASSP. https://arxiv.org/abs/2510.14866

[51] Öztürk, Otroshi Shahreza and Marcel (2026). Demographic Fairness in Multimodal LLMs: A Benchmark of Gender and Ethnicity Bias in Face Verification. CVPR Workshops. https://arxiv.org/abs/2603.25613

[52] Narayan, VS and Patel (2026). FaceXBench: Evaluating Multimodal LLMs on Face Understanding. IEEE T-BIOM. https://arxiv.org/abs/2501.10360

[53] Qin et al. (2025). Face-Human-Bench: A Comprehensive Benchmark of Face and Human Understanding for Multi-modal Assistants. NeurIPS Datasets and Benchmarks. https://arxiv.org/abs/2501.01243

[54] Caldarella et al. (2025). The Phantom Menace: Unmasking Privacy Leakages in Vision-Language Models. ECCV 2024 Workshops (LNCS). https://doi.org/10.1007/978-3-031-92648-8_26

[55] Ma et al. (2025). Benchmarking Vision Language Model Unlearning via Fictitious Facial Identity Dataset. ICLR. https://iclr.cc/virtual/2025/poster/31229

[56] Wang et al. (2024). InstantID: Zero-shot Identity-Preserving Generation in Seconds. arXiv. https://arxiv.org/abs/2401.07519

[57] Kalka et al. (2018). IJB-S: IARPA Janus Surveillance Video Benchmark. IEEE BTAS. https://doi.org/10.1109/BTAS.2018.8698584

[58] Cornett et al. (2023). Expanding Accurate Person Recognition to New Altitudes and Ranges: The BRIAR Dataset. WACV Workshops. https://arxiv.org/abs/2211.01917

[59] Liu et al. (2024). FarSight: A Physics-Driven Whole-Body Biometric System at Large Distance and Altitude. WACV. https://arxiv.org/abs/2306.17206

[60] Wang et al. (2019). Decorrelated Adversarial Learning for Age-Invariant Face Recognition. CVPR. https://arxiv.org/abs/1904.04972

[61] George, Mohammadi and Marcel (2022). Prepended Domain Transformer: Heterogeneous Face Recognition without Bells and Whistles. IEEE TIFS. https://arxiv.org/abs/2210.06529

[62] Kim et al. (2022). Cluster and Aggregate: Face Recognition with Large Probe Set. NeurIPS. https://arxiv.org/abs/2210.10864

[63] Wang et al. (2019). Linkage Based Face Clustering via Graph Convolution Network. CVPR. https://arxiv.org/abs/1903.11306

[64] Yang et al. (2019). Learning to Cluster Faces on an Affinity Graph. CVPR. https://arxiv.org/abs/1904.02749

[65] Wang et al. (2022). Ada-NETS: Face Clustering via Adaptive Neighbour Discovery in the Structure Space. ICLR. https://arxiv.org/abs/2202.03800

[66] Zhang et al. (2026). Enhancing Noise Resilience in Face Clustering via Sparse Differential Transformer. AAAI. https://arxiv.org/abs/2512.22612

[67] Günther et al. (2017). Toward Open-Set Face Recognition. CVPR Workshops. https://arxiv.org/abs/1705.01567

[68] Shi and Jain (2019). Probabilistic Face Embeddings. ICCV. https://arxiv.org/abs/1904.09658

[69] Terhörst et al. (2020). SER-FIQ: Unsupervised Estimation of Face Image Quality Based on Stochastic Embedding Robustness. CVPR. https://arxiv.org/abs/2003.09373

[70] Boutros et al. (2023). CR-FIQA: Face Image Quality Assessment by Learning Sample Relative Classifiability. CVPR. https://arxiv.org/abs/2112.06592

[71] Schlett et al. (2022). Face Image Quality Assessment: A Literature Survey. ACM Computing Surveys. https://doi.org/10.1145/3507901

[72] Conti and Clémençon (2024). Assessing Uncertainty in Similarity Scoring: Performance & Fairness in Face Recognition. ICLR. https://iclr.cc/virtual/2024/poster/17947

[73] NIST (2026). Face Recognition Technology Evaluation (FRTE) 1:1 Verification. NIST evaluation (ongoing; formerly FRVT). https://pages.nist.gov/frvt/html/frvt11.html

[74] Grother, Ngan and Hanaoka (2019). Face Recognition Vendor Test (FRVT) Part 3: Demographic Effects (NISTIR 8280). NIST Interagency Report. https://doi.org/10.6028/NIST.IR.8280

[75] Wang et al. (2019). Racial Faces in-the-Wild: Reducing Racial Bias by Information Maximization Adaptation Network. ICCV. https://arxiv.org/abs/1812.00194

[76] Robinson et al. (2020). Face Recognition: Too Bias, or Not Too Bias?. CVPR Workshops. https://arxiv.org/abs/2002.06483

[77] Drozdowski et al. (2020). Demographic Bias in Biometrics: A Survey on an Emerging Challenge. IEEE Transactions on Technology and Society. https://doi.org/10.1109/TTS.2020.2992344

[78] Otroshi Shahreza and Marcel (2024). Unveiling Synthetic Faces: How Synthetic Datasets Can Expose Real Identities. NeurIPS 2024 Workshop on New Frontiers in Adversarial Machine Learning. https://arxiv.org/abs/2410.24015

[79] Razeghi (2026). On the Capacity of Distinguishable Synthetic Identity Generation under Face Verification. arXiv. https://arxiv.org/abs/2604.10641

[80] Mi et al. (2026). SteerFace: Debiasing Synthetic Face Generation via Adaptive Residue Perturbation. ACM Multimedia. https://arxiv.org/abs/2605.30894

[81] Borsukiewicz et al. (2026). Benchmarking Face Recognition without Real Faces. IJCB. https://arxiv.org/abs/2607.14932

[82] Öztürk et al. (2026). Damnatio Memoriae: Adversarially and Selectively Forgetting Identities in the Embedding Space of Face Recognition Models. arXiv. https://arxiv.org/abs/2609.27115

[83] Huang et al. (2024). Enhanced Face Recognition using Intra-class Incoherence Constraint. ICLR (spotlight). https://iclr.cc/virtual/2024/poster/17584

[84] Deng et al. (2020). RetinaFace: Single-Shot Multi-Level Face Localisation in the Wild. CVPR 2020. https://doi.org/10.1109/CVPR42600.2020.00525

[85] Guo et al. (2022). Sample and Computation Redistribution for Efficient Face Detection. ICLR 2022. https://arxiv.org/abs/2105.04714

[86] Yang et al. (2016). WIDER FACE: A Face Detection Benchmark. CVPR 2016. https://doi.org/10.1109/CVPR.2016.596

[87] Wu et al. (2018). Look at Boundary: A Boundary-Aware Face Alignment Algorithm. CVPR 2018. https://arxiv.org/abs/1805.10483

[88] Wu & Ji (2018). Facial Landmark Detection: A Literature Survey. International Journal of Computer Vision. https://doi.org/10.1007/s11263-018-1097-z

[89] Lee et al. (2020). MaskGAN: Towards Diverse and Interactive Facial Image Manipulation. CVPR 2020. https://arxiv.org/abs/1907.11922

[90] Liu et al. (2020). A New Dataset and Boundary-Attention Semantic Segmentation for Face Parsing. AAAI 2020. https://doi.org/10.1609/aaai.v34i07.6832

[91] Cai et al. (2023). MARLIN: Masked Autoencoder for facial video Representation LearnINg. CVPR 2023. https://doi.org/10.1109/CVPR52729.2023.00150

[92] Qin et al. (2024). Faceptor: A Generalist Model for Face Perception. ECCV 2024. https://arxiv.org/abs/2403.09500

[93] Narayan et al. (2025). FaceXFormer: A Unified Transformer for Facial Analysis. ICCV 2025. https://doi.org/10.1109/ICCV51701.2025.01058

[94] Khirodkar et al. (2024). Sapiens: Foundation for Human Vision Models. ECCV 2024. https://arxiv.org/abs/2408.12569

[95] Oquab et al. (2024). DINOv2: Learning Robust Visual Features without Supervision. Transactions on Machine Learning Research. https://arxiv.org/abs/2304.07193

[96] Wood et al. (2021). Fake It Till You Make It: Face Analysis in the Wild Using Synthetic Data Alone. ICCV 2021. https://doi.org/10.1109/ICCV48922.2021.00366

[97] Narayan et al. (2025). SegFace: Face Segmentation of Long-Tail Classes. AAAI 2025. https://ojs.aaai.org/index.php/AAAI/article/view/32661

[98] Hu et al. (2026). Proto-Former: Unified Facial Landmark Detection by Prototype Transformer. IEEE Transactions on Multimedia. https://doi.org/10.1109/TMM.2026.3668577

[99] Egger et al. (2020). 3D Morphable Face Models—Past, Present, and Future. ACM Transactions on Graphics. https://doi.org/10.1145/3395208

[100] Li et al. (2017). Learning a Model of Facial Shape and Expression from 4D Scans. ACM Transactions on Graphics (SIGGRAPH Asia 2017). https://doi.org/10.1145/3130800.3130813

[101] Sanyal et al. (2019). Learning to Regress 3D Face Shape and Expression From an Image Without 3D Supervision. CVPR 2019. https://doi.org/10.1109/CVPR.2019.00795

[102] Feng et al. (2021). Learning an Animatable Detailed 3D Face Model from In-the-Wild Images. ACM Transactions on Graphics (SIGGRAPH 2021). https://doi.org/10.1145/3450626.3459936

[103] Daněček et al. (2022). EMOCA: Emotion Driven Monocular Face Capture and Animation. CVPR 2022. https://doi.org/10.1109/CVPR52688.2022.01967

[104] Retsinas et al. (2024). 3D Facial Expressions through Analysis-by-Neural-Synthesis. CVPR 2024. https://arxiv.org/abs/2404.04104

[105] Liu et al. (2025). TEASER: Token Enhanced Spatial Modeling for Expressions Reconstruction. ICLR 2025. https://arxiv.org/abs/2502.10982

[106] Giebenhain et al. (2026). Pixel3DMM: Versatile Screen-Space Priors for Single-Image 3D Face Reconstruction. ICLR 2026. https://arxiv.org/abs/2505.00615

[107] Zhu et al. (2026). KaoLRM: Repurposing Pre-Trained Large Reconstruction Models for Parametric 3D Face Reconstruction. 3DV 2026. https://doi.org/10.1109/3DV69130.2026.00070

[108] Kirschstein et al. (2023). NeRSemble: Multi-view Radiance Field Reconstruction of Human Heads. ACM Transactions on Graphics (SIGGRAPH 2023). https://doi.org/10.1145/3592455

[109] Mollahosseini et al. (2019). AffectNet: A Database for Facial Expression, Valence, and Arousal Computing in the Wild. IEEE Transactions on Affective Computing. https://doi.org/10.1109/TAFFC.2017.2740923

[110] Li et al. (2017). Reliable Crowdsourcing and Deep Locality-Preserving Learning for Expression Recognition in the Wild. CVPR 2017. https://doi.org/10.1109/CVPR.2017.277

[111] Jiang et al. (2020). DFEW: A Large-Scale Database for Recognizing Dynamic Facial Expressions in the Wild. ACM Multimedia 2020. https://doi.org/10.1145/3394171.3413620

[112] Wang et al. (2022). FERV39k: A Large-Scale Multi-Scene Dataset for Facial Expression Recognition in Videos. CVPR 2022. https://doi.org/10.1109/CVPR52688.2022.02025

[113] Liu et al. (2022). MAFW: A Large-scale, Multi-modal, Compound Affective Database for Dynamic Facial Expression Recognition in the Wild. ACM Multimedia 2022. https://doi.org/10.1145/3503161.3548190

[114] Kollias & Zafeiriou (2019). Expression, Affect, Action Unit Recognition: Aff-Wild2, Multi-Task Learning and ArcFace. BMVC 2019. https://arxiv.org/abs/1910.04855

[115] Zhang et al. (2014). BP4D-Spontaneous: A High-Resolution Spontaneous 3D Dynamic Facial Expression Database. Image and Vision Computing. https://doi.org/10.1016/j.imavis.2014.06.002

[116] Mavadati et al. (2013). DISFA: A Spontaneous Facial Action Intensity Database. IEEE Transactions on Affective Computing. https://doi.org/10.1109/T-AFFC.2013.4

[117] Luo et al. (2022). Learning Multi-dimensional Edge Feature-based AU Relation Graph for Facial Action Unit Recognition. IJCAI 2022. https://doi.org/10.24963/ijcai.2022/173

[118] Li & Deng (2022). Deep Facial Expression Recognition: A Survey. IEEE Transactions on Affective Computing. https://doi.org/10.1109/TAFFC.2020.2981446

[119] Wang et al. (2024). A Survey on Facial Expression Recognition of Static and Dynamic Emotions. arXiv preprint. https://arxiv.org/abs/2408.15777

[120] Georgiou et al. (2026). Facial Expression Recognition in the Deep Learning Era: A Systematic Multi-Criteria Review of Methods, Models, Datasets, Performance, Challenges, and Future Research Directions. arXiv preprint. https://arxiv.org/abs/2606.08612

[121] Li et al. (2022). Deep Learning for Micro-Expression Recognition: A Survey. IEEE Transactions on Affective Computing. https://doi.org/10.1109/TAFFC.2022.3205170

[122] Radford et al. (2021). Learning Transferable Visual Models From Natural Language Supervision. ICML 2021. https://arxiv.org/abs/2103.00020

[123] Zhao & Patras (2023). Prompting Visual-Language Models for Dynamic Facial Expression Recognition. BMVC 2023. https://arxiv.org/abs/2308.13382

[124] Foteinopoulou & Patras (2024). EmoCLIP: A Vision-Language Method for Zero-Shot Video Facial Expression Recognition. FG 2024. https://doi.org/10.1109/FG59268.2024.10581982

[125] Lian et al. (2024). GPT-4V with Emotion: A Zero-shot Benchmark for Generalized Emotion Recognition. Information Fusion. https://doi.org/10.1016/j.inffus.2024.102367

[126] Li et al. (2024). Facial Affective Behavior Analysis with Instruction Tuning. ECCV 2024. https://www.ecva.net/papers/eccv_2024/papers_ECCV/html/2709_ECCV_2024_paper.php

[127] Cheng et al. (2024). Emotion-LLaMA: Multimodal Emotion Recognition and Reasoning with Instruction Tuning. NeurIPS 2024. https://proceedings.neurips.cc/paper_files/paper/2024/hash/c7f43ada17acc234f568dc66da527418-Abstract.html

[128] Lian et al. (2025). AffectGPT: A New Dataset, Model, and Benchmark for Emotion Understanding with Multimodal Large Language Models. ICML 2025. https://proceedings.mlr.press/v267/lian25a.html

[129] Hu et al. (2025). FEALLM: Advancing Facial Emotion Analysis in Multimodal Large Language Models with Emotional Synergy and Reasoning. ACM Multimedia 2025. https://doi.org/10.1145/3746027.3755352

[130] Shou et al. (2025). Multimodal Large Language Models Meet Multimodal Emotion Recognition and Reasoning: A Survey. arXiv preprint. https://arxiv.org/abs/2509.24322

[131] Zhao et al. (2025). R1-Omni: Explainable Omni-Multimodal Emotion Recognition with Reinforcement Learning. arXiv preprint. https://arxiv.org/abs/2503.05379

[132] Zhang et al. (2025). Rethinking Facial Expression Recognition in the Era of Multimodal Large Language Models: Benchmark, Datasets, and Beyond. arXiv preprint. https://arxiv.org/abs/2511.00389

[133] Liu et al. (2026). ActFER: Agentic Facial Expression Recognition via Active Tool-Augmented Visual Reasoning. ACM Multimedia 2026. https://doi.org/10.1145/3767308.3835816

[134] Zhang et al. (2026). MME-Emotion: A Holistic Evaluation Benchmark for Emotional Intelligence in Multimodal Large Language Models. ICLR 2026. https://arxiv.org/abs/2508.09210

[135] Xing et al. (2026). EmotionHallucer: Evaluating Emotion Hallucinations in Multimodal Large Language Models. ICLR 2026. https://arxiv.org/abs/2505.11405

[136] Fan et al. (2025). MEGC2025: Micro-Expression Grand Challenge on Spot Then Recognize and Visual Question Answering. ACM Multimedia 2025. https://doi.org/10.1145/3746027.3762065

[137] Liu et al. (2015). Deep Learning Face Attributes in the Wild. ICCV 2015. https://arxiv.org/abs/1411.7766

[138] Kärkkäinen & Joo (2021). FairFace: Face Attribute Dataset for Balanced Race, Gender, and Age for Bias Measurement and Mitigation. WACV 2021. https://doi.org/10.1109/WACV48630.2021.00159

[139] Zhang et al. (2017). Age Progression/Regression by Conditional Adversarial Autoencoder. CVPR 2017. https://doi.org/10.1109/CVPR.2017.463

[140] Paplhám & Franc (2024). A Call to Reflect on Evaluation Practices for Age Estimation: Comparative Analysis of the State-of-the-Art and a Unified Benchmark. CVPR 2024. https://doi.org/10.1109/CVPR52733.2024.00120

[141] Kuprashevich & Tolstykh (2023). MiVOLO: Multi-input Transformer for Age and Gender Estimation. arXiv preprint. https://arxiv.org/abs/2307.04616

[142] Kuprashevich et al. (2024). Beyond Specialization: Assessing the Capabilities of MLLMs in Age and Gender Estimation. arXiv preprint. https://arxiv.org/abs/2403.02302

[143] Ren et al. (2026). Out of the Box Age Estimation through Facial Imagery: A Comprehensive Benchmark of Vision-Language Models vs. out-of-the-box Traditional Architectures. arXiv preprint. https://arxiv.org/abs/2602.07815

[144] Zhang et al. (2019). MPIIGaze: Real-World Dataset and Deep Appearance-Based Gaze Estimation. IEEE TPAMI. https://doi.org/10.1109/TPAMI.2017.2778103

[145] Zhang et al. (2020). ETH-XGaze: A Large Scale Dataset for Gaze Estimation under Extreme Head Pose and Gaze Variation. ECCV 2020. https://arxiv.org/abs/2007.15837

[146] Kellnhofer et al. (2019). Gaze360: Physically Unconstrained Gaze Estimation in the Wild. ICCV 2019. https://doi.org/10.1109/ICCV.2019.00701

[147] Cheng et al. (2024). Appearance-Based Gaze Estimation With Deep Learning: A Review and Benchmark. IEEE TPAMI. https://doi.org/10.1109/TPAMI.2024.3393571

[148] Hempel et al. (2024). Toward Robust and Unconstrained Full Range of Rotation Head Pose Estimation. IEEE Transactions on Image Processing. https://doi.org/10.1109/TIP.2024.3378180

[149] Qin et al. (2026). UniGaze: Towards Universal Gaze Estimation via Large-scale Pre-Training. WACV 2026. https://doi.org/10.1109/WACV61042.2026.00563

[150] Ryan et al. (2025). Gaze-LLE: Gaze Target Estimation via Large-Scale Learned Encoders. CVPR 2025. https://doi.org/10.1109/CVPR52734.2025.02689

[151] Wang et al. (2021). Towards Real-World Blind Face Restoration with Generative Facial Prior. CVPR 2021. https://doi.org/10.1109/CVPR46437.2021.00905

[152] Zhou et al. (2022). Towards Robust Blind Face Restoration with Codebook Lookup Transformer. NeurIPS 2022. https://arxiv.org/abs/2206.11253

[153] Tsai et al. (2024). Dual Associated Encoder for Face Restoration. ICLR 2024. https://arxiv.org/abs/2308.07314

[154] Lin et al. (2024). DiffBIR: Toward Blind Image Restoration with Generative Diffusion Prior. ECCV 2024. https://ecva.net/papers/eccv_2024/papers_ECCV/html/7690_ECCV_2024_paper.php

[155] Wang et al. (2025). OSDFace: One-Step Diffusion Model for Face Restoration. CVPR 2025. https://doi.org/10.1109/CVPR52734.2025.01178

[156] Li et al. (2025). InterLCM: Low-Quality Images as Intermediate States of Latent Consistency Models for Effective Blind Face Restoration. ICLR 2025. https://arxiv.org/abs/2502.02215

[157] Ohayon et al. (2025). Posterior-Mean Rectified Flow: Towards Minimum MSE Photo-Realistic Image Restoration. ICLR 2025. https://arxiv.org/abs/2410.00418

[158] Li et al. (2025). Survey on Deep Face Restoration: From Non-blind to Blind and Beyond. ACM Computing Surveys. https://doi.org/10.1145/3778162

[159] Tao et al. (2025). Overcoming False Illusions in Real-World Face Restoration with Multi-Modal Guided Diffusion Model. ICLR 2025. https://arxiv.org/abs/2410.04161

[160] Ma et al. (2025). VQualA 2025 Challenge on Face Image Quality Assessment: Methods and Results. ICCV 2025 Workshops. https://doi.org/10.1109/ICCVW69036.2025.00365

[161] Sarıtaş et al. (2026). Employing Vision-Language Models for Face Image Quality Assessment. FG 2026. https://doi.org/10.1109/FG67764.2026.11557013

[162] Wang et al. (2025). FaceBench: A Multi-View Multi-Level Facial Attribute VQA Dataset for Benchmarking Face Perception MLLMs. CVPR 2025. https://doi.org/10.1109/CVPR52734.2025.00855

[163] Liu et al. (2026). Human-MME: A Holistic Evaluation Benchmark for Human-Centric Multimodal Large Language Models. ICLR 2026. https://arxiv.org/abs/2509.26165

[164] Chaubey et al. (2026). Face-LLaVA: Facial Expression and Attribute Understanding through Instruction Tuning. WACV 2026. https://doi.org/10.1109/WACV61042.2026.00260

[165] Otroshi Shahreza & Marcel (2025). FaceLLM: A Multimodal Large Language Model for Face Understanding. ICCV 2025 Workshops. https://doi.org/10.1109/ICCVW69036.2025.00390

[166] Li et al. (2025). FaceInsight: A Multimodal Large Language Model for Face Perception. ACM Multimedia 2025. https://doi.org/10.1145/3746027.3755634

[167] Zhao et al. (2025). FaVChat: Hierarchical Prompt-Query Guided Facial Video Understanding with Data-Efficient GRPO. arXiv preprint. https://arxiv.org/abs/2503.09158

[168] Li et al. (2026). UniF²ace: A Unified Fine-grained Face Understanding and Generation Model. ICLR 2026. https://arxiv.org/abs/2503.08120

[169] Dai et al. (2024). 15M Multimodal Facial Image-Text Dataset. arXiv preprint. https://arxiv.org/abs/2407.08515

[170] Zhu et al. (2016). Face Alignment Across Large Poses: A 3D Solution. CVPR 2016. https://doi.org/10.1109/CVPR.2016.23

[171] Yan et al. (2014). CASME II: An Improved Spontaneous Micro-Expression Database and the Baseline Evaluation. PLoS ONE. https://doi.org/10.1371/journal.pone.0086041

[172] Barrett et al. (2019). Emotional Expressions Reconsidered: Challenges to Inferring Emotion From Human Facial Movements. Psychological Science in the Public Interest. https://doi.org/10.1177/1529100619832930

[173] European Parliament & Council of the EU (2024). Regulation (EU) 2024/1689 laying down harmonised rules on artificial intelligence (Artificial Intelligence Act). Official Journal of the European Union (OJ L, 2024/1689). https://eur-lex.europa.eu/eli/reg/2024/1689/oj

[174] Wang et al. (2024). A Unique M-Pattern for Micro-Expression Spotting in Long Videos. ICLR 2024. https://iclr.cc/virtual/2024/poster/19010

[175] Deng et al. (2025). Gaussian-Based Instance-Adaptive Intensity Modeling for Point-Supervised Facial Expression Spotting. ICLR 2025. https://iclr.cc/virtual/2025/poster/28978

[176] Sharafi et al. (2026). Personalized Feature Translation for Expression Recognition: An Efficient Source-Free Domain Adaptation Method. ICLR 2026. https://arxiv.org/abs/2508.09202

[177] Deng et al. (2026). From Pixels to Semantics: Unified Facial Action Representation Learning for Micro-Expression Analysis. ICLR 2026. https://iclr.cc/virtual/2026/poster/10006566

[178] Gowda et al. (2023). From Pixels to Portraits: A Comprehensive Survey of Talking Head Generation Techniques and Applications. arXiv preprint. https://arxiv.org/abs/2308.16041

[179] Rakesh et al. (2025). Advancing Talking Head Generation: A Comprehensive Survey of Multi-Modal Methodologies, Datasets, Evaluation Metrics, and Loss Functions. arXiv preprint. https://arxiv.org/abs/2507.02900

[180] Meng et al. (2026). A Survey of Talking Head Synthesis Techniques: Portrait Generation, Driving Mechanisms, and Editing. ACM Computing Surveys. https://doi.org/10.1145/3785656

[181] Long et al. (2026). Talking Head Generation: A Comprehensive Survey. IEEE TPAMI. https://doi.org/10.1109/tpami.2026.3752684

[182] Xue et al. (2025). Human Motion Video Generation: A Survey. IEEE TPAMI (accepted). https://arxiv.org/abs/2509.03883

[183] Zhang et al. (2025). A Survey on Personalized Content Synthesis with Diffusion Models. Machine Intelligence Research 22(5). https://arxiv.org/abs/2405.05538

[184] Wei et al. (2025). Personalized Image Generation with Deep Generative Models: A Decade Survey. arXiv preprint. https://arxiv.org/abs/2502.13081

[185] Melnik et al. (2024). Face Generation and Editing with StyleGAN: A Survey. IEEE TPAMI 46(5). https://arxiv.org/abs/2212.09102

[186] Li et al. (2026). Towards High Fidelity Face Swapping: A Comprehensive Survey and New Benchmark. arXiv preprint. https://arxiv.org/abs/2605.00883

[187] Pei et al. (2024). Deepfake Generation and Detection: A Benchmark and Survey. ACM Computing Surveys (accepted). https://arxiv.org/abs/2403.17881

[188] Wang et al. (2024). A Survey on 3D Human Avatar Modeling -- From Reconstruction to Generation. arXiv preprint. https://arxiv.org/abs/2406.04253

[189] Hu et al. (2024). Animate Anyone: Consistent and Controllable Image-to-Video Synthesis for Character Animation. CVPR 2024. https://arxiv.org/abs/2311.17117

[190] Lin et al. (2025). OmniHuman-1: Rethinking the Scaling-Up of One-Stage Conditioned Human Animation Models. ICCV 2025. https://arxiv.org/abs/2502.01061

[191] Chen et al. (2026). Phantom-Data : Towards a General Subject-Consistent Video Generation Dataset. ICLR 2026. https://arxiv.org/abs/2506.18851

[192] Karras et al. (2019). A Style-Based Generator Architecture for Generative Adversarial Networks. CVPR 2019. https://arxiv.org/abs/1812.04948

[193] Karras et al. (2018). Progressive Growing of GANs for Improved Quality, Stability, and Variation. ICLR 2018. https://arxiv.org/abs/1710.10196

[194] Shen et al. (2020). Interpreting the Latent Space of GANs for Semantic Face Editing. CVPR 2020. https://arxiv.org/abs/1907.10786

[195] Patashnik et al. (2021). StyleCLIP: Text-Driven Manipulation of StyleGAN Imagery. ICCV 2021. https://arxiv.org/abs/2103.17249

[196] Siarohin et al. (2019). First Order Motion Model for Image Animation. NeurIPS 2019. https://arxiv.org/abs/2003.00196

[197] Wang et al. (2021). One-Shot Free-View Neural Talking-Head Synthesis for Video Conferencing. CVPR 2021. https://arxiv.org/abs/2011.15126

[198] Drobyshev et al. (2022). MegaPortraits: One-shot Megapixel Neural Head Avatars. ACM Multimedia 2022. https://arxiv.org/abs/2207.07621

[199] Li et al. (2020). FaceShifter: Towards High Fidelity And Occlusion Aware Face Swapping. CVPR 2020. https://arxiv.org/abs/1912.13457

[200] Chen et al. (2020). SimSwap: An Efficient Framework For High Fidelity Face Swapping. ACM Multimedia 2020. https://arxiv.org/abs/2106.06340

[201] Prajwal et al. (2020). A Lip Sync Expert Is All You Need for Speech to Lip Generation In The Wild. ACM Multimedia 2020. https://arxiv.org/abs/2008.10010

[202] Chung and Zisserman (2017). Out of Time: Automated Lip Sync in the Wild. ACCV 2016 Workshops (LNCS). https://doi.org/10.1007/978-3-319-54427-4_19

[203] Zhang et al. (2023). SadTalker: Learning Realistic 3D Motion Coefficients for Stylized Audio-Driven Single Image Talking Face Animation. CVPR 2023. https://arxiv.org/abs/2211.12194

[204] Fan et al. (2022). FaceFormer: Speech-Driven 3D Facial Animation with Transformers. CVPR 2022. https://arxiv.org/abs/2112.05329

[205] Mildenhall et al. (2020). NeRF: Representing Scenes as Neural Radiance Fields for View Synthesis. ECCV 2020. https://arxiv.org/abs/2003.08934

[206] Gafni et al. (2021). Dynamic Neural Radiance Fields for Monocular 4D Facial Avatar Reconstruction. CVPR 2021. https://arxiv.org/abs/2012.03065

[207] Guo et al. (2021). AD-NeRF: Audio Driven Neural Radiance Fields for Talking Head Synthesis. ICCV 2021. https://arxiv.org/abs/2103.11078

[208] Ye et al. (2023). GeneFace: Generalized and High-Fidelity Audio-Driven 3D Talking Face Synthesis. ICLR 2023. https://arxiv.org/abs/2301.13430

[209] Chan et al. (2022). Efficient Geometry-aware 3D Generative Adversarial Networks. CVPR 2022. https://arxiv.org/abs/2112.07945

[210] An et al. (2023). PanoHead: Geometry-Aware 3D Full-Head Synthesis in 360$^{\circ}$. CVPR 2023. https://arxiv.org/abs/2303.13071

[211] Rombach et al. (2022). High-Resolution Image Synthesis with Latent Diffusion Models. CVPR 2022. https://arxiv.org/abs/2112.10752

[212] Ruiz et al. (2023). DreamBooth: Fine Tuning Text-to-Image Diffusion Models for Subject-Driven Generation. CVPR 2023. https://arxiv.org/abs/2208.12242

[213] Gal et al. (2023). An Image is Worth One Word: Personalizing Text-to-Image Generation using Textual Inversion. ICLR 2023. https://arxiv.org/abs/2208.01618

[214] Ye et al. (2023). IP-Adapter: Text Compatible Image Prompt Adapter for Text-to-Image Diffusion Models. arXiv preprint. https://arxiv.org/abs/2308.06721

[215] Li et al. (2024). PhotoMaker: Customizing Realistic Human Photos via Stacked ID Embedding. CVPR 2024. https://arxiv.org/abs/2312.04461

[216] Guo et al. (2024). PuLID: Pure and Lightning ID Customization via Contrastive Alignment. NeurIPS 2024. https://arxiv.org/abs/2404.16022

[217] Tian et al. (2024). EMO: Emote Portrait Alive -- Generating Expressive Portrait Videos with Audio2Video Diffusion Model under Weak Conditions. ECCV 2024. https://arxiv.org/abs/2402.17485

[218] Jiang et al. (2025). Loopy: Taming Audio-Driven Portrait Avatar with Long-Term Motion Dependency. ICLR 2025 (Oral). https://arxiv.org/abs/2409.02634

[219] Cui et al. (2025). Hallo2: Long-Duration and High-Resolution Audio-Driven Portrait Image Animation. ICLR 2025. https://arxiv.org/abs/2410.07718

[220] Xu et al. (2024). VASA-1: Lifelike Audio-Driven Talking Faces Generated in Real Time. NeurIPS 2024 (Oral). https://arxiv.org/abs/2404.10667

[221] He et al. (2024). GAIA: Zero-shot Talking Avatar Generation. ICLR 2024. https://arxiv.org/abs/2311.15230

[222] Ye et al. (2024). Real3D-Portrait: One-shot Realistic 3D Talking Portrait Synthesis. ICLR 2024 (Spotlight). https://arxiv.org/abs/2401.08503

[223] Li et al. (2024). LatentSync: Taming Audio-Conditioned Latent Diffusion Models for Lip Sync with SyncNet Supervision. arXiv preprint. https://arxiv.org/abs/2412.09262

[224] Zhao et al. (2023). DiffSwap: High-Fidelity and Controllable Face Swapping via 3D-Aware Masked Diffusion. CVPR 2023. https://openaccess.thecvf.com/content/CVPR2023/html/Zhao_DiffSwap_High-Fidelity_and_Controllable_Face_Swapping_via_3D-Aware_Masked_Diffusion_CVPR_2023_paper.html

[225] Huang et al. (2023). Collaborative Diffusion for Multi-Modal Face Generation and Editing. CVPR 2023. https://arxiv.org/abs/2304.10530

[226] Chen et al. (2025). Cafe-Talk: Generating 3D Talking Face Animation with Multimodal Coarse- and Fine-grained Control. ICLR 2025. https://arxiv.org/abs/2503.14517

[227] Guo et al. (2024). LivePortrait: Efficient Portrait Animation with Stitching and Retargeting Control. arXiv preprint. https://arxiv.org/abs/2407.03168

[228] Xie et al. (2024). X-Portrait: Expressive Portrait Animation with Hierarchical Motion Attention. SIGGRAPH 2024. https://arxiv.org/abs/2403.15931

[229] Zhao et al. (2025). X-NeMo: Expressive Neural Motion Reenactment via Disentangled Latent Attention. ICLR 2025. https://arxiv.org/abs/2507.23143

[230] Kerbl et al. (2023). 3D Gaussian Splatting for Real-Time Radiance Field Rendering. ACM Transactions on Graphics 42(4). https://arxiv.org/abs/2308.04079

[231] Qian et al. (2024). GaussianAvatars: Photorealistic Head Avatars with Rigged 3D Gaussians. CVPR 2024. https://arxiv.org/abs/2312.02069

[232] Xu et al. (2024). Gaussian Head Avatar: Ultra High-Fidelity Head Avatar via Dynamic Gaussians. CVPR 2024. https://openaccess.thecvf.com/content/CVPR2024/html/Xu_Gaussian_Head_Avatar_Ultra_High-fidelity_Head_Avatar_via_Dynamic_Gaussians_CVPR_2024_paper.html

[233] Li et al. (2024). TalkingGaussian: Structure-Persistent 3D Talking Head Synthesis via Gaussian Splatting. ECCV 2024. https://arxiv.org/abs/2404.15264

[234] Chu and Harada (2024). Generalizable and Animatable Gaussian Head Avatar. NeurIPS 2024. https://arxiv.org/abs/2410.07971

[235] He et al. (2025). LAM: Large Avatar Model for One-shot Animatable Gaussian Head. SIGGRAPH 2025. https://arxiv.org/abs/2502.17796

[236] Kirschstein et al. (2025). Avat3r: Large Animatable Gaussian Reconstruction Model for High-fidelity 3D Head Avatars. ICCV 2025. https://arxiv.org/abs/2502.20220

[237] Ji et al. (2026). FastGHA: Generalized Few-Shot 3D Gaussian Head Avatars with Real-Time Animation. ICLR 2026. https://arxiv.org/abs/2601.13837

[238] Taubner et al. (2025). CAP4D: Creating Animatable 4D Portrait Avatars with Morphable Multi-View Diffusion Models. CVPR 2025. https://arxiv.org/abs/2412.12093

[239] Peebles and Xie (2023). Scalable Diffusion Models with Transformers. ICCV 2023. https://arxiv.org/abs/2212.09748

[240] Lipman et al. (2023). Flow Matching for Generative Modeling. ICLR 2023. https://arxiv.org/abs/2210.02747

[241] Kong et al. (2024). HunyuanVideo: A Systematic Framework For Large Video Generative Models. arXiv preprint (technical report). https://arxiv.org/abs/2412.03603

[242] Wan Team (2025). Wan: Open and Advanced Large-Scale Video Generative Models. arXiv preprint (technical report). https://arxiv.org/abs/2503.20314

[243] Cui et al. (2025). Hallo3: Highly Dynamic and Realistic Portrait Image Animation with Video Diffusion Transformer. CVPR 2025. https://arxiv.org/abs/2412.00733

[244] Lin et al. (2025). CyberHost: Taming Audio-driven Avatar Diffusion Model with Region Codebook Attention. ICLR 2025 (Oral). https://arxiv.org/abs/2409.01876

[245] Kong et al. (2025). Let Them Talk: Audio-Driven Multi-Person Conversational Video Generation. NeurIPS 2025. https://arxiv.org/abs/2505.22647

[246] Yang et al. (2025). InfiniteTalk: Audio-driven Video Generation for Sparse-Frame Video Dubbing. arXiv preprint. https://arxiv.org/abs/2508.14033

[247] Yuan et al. (2025). Identity-Preserving Text-to-Video Generation by Frequency Decomposition. CVPR 2025. https://arxiv.org/abs/2411.17440

[248] Zhong et al. (2025). Concat-ID: Towards Universal Identity-Preserving Video Synthesis. arXiv preprint. https://arxiv.org/abs/2503.14151

[249] Deng et al. (2026). MAGREF: Masked Guidance for Any-Reference Video Generation with Subject Disentanglement. ICLR 2026. https://arxiv.org/abs/2505.23742

[250] Jiang et al. (2025). InfiniteYou: Flexible Photo Recrafting While Preserving Your Identity. ICCV 2025 (Highlight). https://arxiv.org/abs/2503.16418

[251] Shao et al. (2024). VividFace: A Diffusion-Based Hybrid Framework for High-Fidelity Video Face Swapping. arXiv preprint. https://arxiv.org/abs/2412.11279

[252] Wang et al. (2025). DynamicFace: High-Quality and Consistent Face Swapping for Image and Video using Composable 3D Facial Priors. ICCV 2025. https://arxiv.org/abs/2501.08553

[253] Guo et al. (2026). DreamID-V:Bridging the Image-to-Video Gap for High-Fidelity Face Swapping via Diffusion Transformer. arXiv preprint. https://arxiv.org/abs/2601.01425

[254] Zhang et al. (2026). LaTo: Landmark-tokenized Diffusion Transformer for Fine-grained Human Face Editing. ICLR 2026. https://arxiv.org/abs/2509.25731

[255] Xu et al. (2026). WithAnyone: Towards Controllable and ID Consistent Image Generation. ICLR 2026. https://arxiv.org/abs/2510.14975

[256] Jiang et al. (2026). OmniHuman-1.5: Instilling an Active Mind in Avatars via Cognitive Simulation. ICLR 2026 (Oral). https://arxiv.org/abs/2508.19209

[257] Low and Wang (2025). TalkingMachines: Real-Time Audio-Driven FaceTime-Style Video via Autoregressive Diffusion Models. arXiv preprint. https://arxiv.org/abs/2506.03099

[258] Sun et al. (2026). StreamAvatar: Streaming Diffusion Models for Real-Time Interactive Human Avatars. CVPR 2026. https://arxiv.org/abs/2512.22065

[259] Cui et al. (2026). AvatarForcing: One-Step Streaming Talking Avatars via Local-Future Sliding-Window Denoising. arXiv preprint. https://arxiv.org/abs/2603.14331

[260] Zhu et al. (2025). INFP: Audio-Driven Interactive Head Generation in Dyadic Conversations. CVPR 2025. https://arxiv.org/abs/2412.04037

[261] Zhang et al. (2026). SpeakerVid-5M: A Large-Scale High-Quality Dataset for Audio-Visual Dyadic Interactive Human Generation. ICLR 2026. https://arxiv.org/abs/2507.09862

[262] Lai et al. (2025). InstantPortrait: One-Step Portrait Editing via Diffusion Multi-Objective Distillation. ICLR 2025. https://iclr.cc/virtual/2025/poster/29200

[263] Low et al. (2025). Ovi: Twin Backbone Cross-Modal Fusion for Audio-Video Generation. arXiv preprint. https://arxiv.org/abs/2510.01284

[264] Zhang et al. (2026). UniAVGen: Unified Audio and Video Generation with Asymmetric Cross-Modal Interactions. CVPR 2026. https://arxiv.org/abs/2511.03334

[265] Li et al. (2026). UniTalking: A Unified Audio-Video Framework for Talking Portrait Generation. CVPR 2026 Findings. https://arxiv.org/abs/2603.01418

[266] Heusel et al. (2017). GANs Trained by a Two Time-Scale Update Rule Converge to a Local Nash Equilibrium. NeurIPS 2017. https://arxiv.org/abs/1706.08500

[267] Unterthiner et al. (2018). Towards Accurate Generative Models of Video: A New Metric & Challenges. arXiv preprint. https://arxiv.org/abs/1812.01717

[268] Quignon et al. (2026). THEval. Evaluation Framework for Talking Head Video Generation. CVPR 2026 Findings. https://arxiv.org/abs/2511.04520

[269] Yuan et al. (2025). OpenS2V-Nexus: A Detailed Benchmark and Million-Scale Dataset for Subject-to-Video Generation. NeurIPS 2025. https://arxiv.org/abs/2505.20292

[270] Xu et al. (2026). Vera: Identity-Faithful Human Subject-to-Video Generation. arXiv preprint. https://arxiv.org/abs/2607.20247

[271] Chung et al. (2018). VoxCeleb2: Deep Speaker Recognition. Interspeech 2018. https://arxiv.org/abs/1806.05622

[272] Afouras et al. (2018). LRS3-TED: a large-scale dataset for visual speech recognition. arXiv preprint. https://arxiv.org/abs/1809.00496

[273] Zhang et al. (2021). Flow-guided One-shot Talking Face Generation with a High-resolution Audio-visual Dataset. CVPR 2021. https://openaccess.thecvf.com/content/CVPR2021/html/Zhang_Flow-Guided_One-Shot_Talking_Face_Generation_With_a_High-Resolution_Audio-Visual_Dataset_CVPR_2021_paper.html

[274] Wang et al. (2020). MEAD: A Large-Scale Audio-Visual Dataset for Emotional Talking-Face Generation. ECCV 2020. https://doi.org/10.1007/978-3-030-58589-1_42

[275] Zhu et al. (2022). CelebV-HQ: A Large-Scale Video Facial Attributes Dataset. ECCV 2022. https://arxiv.org/abs/2207.12393

[276] Yu et al. (2023). CelebV-Text: A Large-Scale Facial Text-Video Dataset. CVPR 2023. https://arxiv.org/abs/2303.14717

[277] Le et al. (2023). Anti-DreamBooth: Protecting users from personalized text-to-image synthesis. ICCV 2023. https://arxiv.org/abs/2303.15433

[278] Cheng et al. (2025). DAWN: Dynamic Frame Avatar with Non-autoregressive Diffusion Framework for Talking Head Video Generation. ICLR 2025. https://arxiv.org/abs/2410.13726

[279] Tolosana et al. (2020). DeepFakes and Beyond: A Survey of Face Manipulation and Fake Detection. Information Fusion. https://arxiv.org/abs/2001.00179

[280] Rössler et al. (2019). FaceForensics++: Learning to Detect Manipulated Facial Images. ICCV 2019. https://arxiv.org/abs/1901.08971

[281] Lin et al. (2024). Detecting Multimedia Generated by Large AI Models: A Survey. arXiv preprint. https://arxiv.org/abs/2402.00045

[282] Croitoru et al. (2026). Deepfake Media Generation and Detection in the Generative AI Era: A Survey and Outlook. ACM Computing Surveys. https://arxiv.org/abs/2411.19537

[283] Li et al. (2020). Celeb-DF: A Large-scale Challenging Dataset for DeepFake Forensics. CVPR 2020. https://arxiv.org/abs/1909.12962

[284] Dolhansky et al. (2020). The DeepFake Detection Challenge (DFDC) Dataset. arXiv preprint. https://arxiv.org/abs/2006.07397

[285] Li et al. (2020). Face X-ray for More General Face Forgery Detection. CVPR 2020. https://arxiv.org/abs/1912.13458

[286] Qian et al. (2020). Thinking in Frequency: Face Forgery Detection by Mining Frequency-aware Clues. ECCV 2020. https://arxiv.org/abs/2007.09355

[287] Haliassos et al. (2021). Lips Don't Lie: A Generalisable and Robust Approach to Face Forgery Detection. CVPR 2021. https://arxiv.org/abs/2012.07657

[288] Shiohara and Yamasaki (2022). Detecting Deepfakes with Self-Blended Images. CVPR 2022. https://arxiv.org/abs/2204.08376

[289] Yan et al. (2023). UCF: Uncovering Common Features for Generalizable Deepfake Detection. ICCV 2023. https://arxiv.org/abs/2304.13949

[290] Yan et al. (2023). DeepfakeBench: A Comprehensive Benchmark of Deepfake Detection. NeurIPS 2023 Datasets and Benchmarks. https://arxiv.org/abs/2307.01426

[291] Yan et al. (2024). DF40: Toward Next-Generation Deepfake Detection. NeurIPS 2024 Datasets and Benchmarks. https://arxiv.org/abs/2406.13495

[292] Wang et al. (2020). CNN-generated images are surprisingly easy to spot... for now. CVPR 2020. https://arxiv.org/abs/1912.11035

[293] Yu et al. (2019). Attributing Fake Images to GANs: Learning and Analyzing GAN Fingerprints. ICCV 2019. https://arxiv.org/abs/1811.08180

[294] Asnani et al. (2023). Reverse Engineering of Generative Models: Inferring Model Hyperparameters from Generated Images. IEEE TPAMI. https://arxiv.org/abs/2106.07873

[295] Corvi et al. (2023). On the detection of synthetic images generated by diffusion models. ICASSP 2023. https://arxiv.org/abs/2211.00680

[296] Wang et al. (2023). DIRE for Diffusion-Generated Image Detection. ICCV 2023. https://arxiv.org/abs/2303.09295

[297] Ricker et al. (2024). AEROBLADE: Training-Free Detection of Latent Diffusion Images Using Autoencoder Reconstruction Error. CVPR 2024. https://arxiv.org/abs/2401.17879

[298] Tan et al. (2024). Rethinking the Up-Sampling Operations in CNN-based Generative Network for Generalizable Deepfake Detection. CVPR 2024. https://arxiv.org/abs/2312.10461

[299] Ojha et al. (2023). Towards Universal Fake Image Detectors that Generalize Across Generative Models. CVPR 2023. https://arxiv.org/abs/2302.10174

[300] Zhu et al. (2023). GenImage: A Million-Scale Benchmark for Detecting AI-Generated Image. NeurIPS 2023 Datasets and Benchmarks. https://arxiv.org/abs/2306.08571

[301] Shao et al. (2025). DeepFake-Adapter: Dual-Level Adapter for DeepFake Detection. International Journal of Computer Vision. https://arxiv.org/abs/2306.00863

[302] Yan et al. (2025). Orthogonal Subspace Decomposition for Generalizable AI-Generated Image Detection. ICML 2025. https://arxiv.org/abs/2411.15633

[303] Park and Owens (2025). Community Forensics: Using Thousands of Generators to Train Fake Image Detectors. CVPR 2025. https://arxiv.org/abs/2411.04125

[304] Wang et al. (2025). Scaling Laws for Deepfake Detection. arXiv preprint. https://arxiv.org/abs/2510.16320

[305] Sundara Rajan et al. (2025). Aligned Datasets Improve Detection of Latent Diffusion-Generated Images. ICLR 2025. https://arxiv.org/abs/2410.11835

[306] Qin et al. (2026). Scaling Up AI-Generated Image Detection with Generator-Aware Prototypes. CVPR 2026. https://arxiv.org/abs/2512.12982

[307] Chen et al. (2026). DeMamba: AI-Generated Video Detection on Million-Scale GenVideo Benchmark. Science China Information Sciences. https://arxiv.org/abs/2405.19707

[308] Ni et al. (2026). GenVidBench: A 6-Million Benchmark for AI-Generated Video Detection. AAAI 2026. https://arxiv.org/abs/2501.11340

[309] Hou et al. (2026). Detecting AI-Generated Video: A Vision-Language Dual-View Survey. Findings of ACL 2026. https://arxiv.org/abs/2607.10787

[310] Xu et al. (2025). ManipShield: A Unified Framework for Image Manipulation Detection, Localization and Explanation. arXiv preprint. https://arxiv.org/abs/2511.14259

[311] Guillaro et al. (2023). TruFor: Leveraging all-round clues for trustworthy image forgery detection and localization. CVPR 2023. https://arxiv.org/abs/2212.10957

[312] Guo et al. (2023). Hierarchical Fine-Grained Image Forgery Detection and Localization. CVPR 2023. https://arxiv.org/abs/2303.17111

[313] Jia et al. (2024). Can ChatGPT Detect DeepFakes? A Study of Using Multimodal Large Language Models for Media Forensics. CVPR 2024 Workshops. https://arxiv.org/abs/2403.14077

[314] Zhang et al. (2024). Common Sense Reasoning for Deepfake Detection. ECCV 2024. https://arxiv.org/abs/2402.00126

[315] Li et al. (2025). FakeBench: Probing Explainable Fake Image Detection via Large Multimodal Models. IEEE TIFS. https://arxiv.org/abs/2404.13306

[316] Ye et al. (2025). LOKI: A Comprehensive Synthetic Data Detection Benchmark using Large Multimodal Models. ICLR 2025. https://arxiv.org/abs/2410.09732

[317] Xu et al. (2025). FakeShield: Explainable Image Forgery Detection and Localization via Multi-modal Large Language Models. ICLR 2025. https://arxiv.org/abs/2410.02761

[318] Huang et al. (2025). SIDA: Social Media Image Deepfake Detection, Localization and Explanation with Large Multimodal Model. CVPR 2025. https://arxiv.org/abs/2412.04292

[319] Wen et al. (2025). Spot the Fake: Large Multimodal Model-Based Synthetic Image Detection with Artifact Explanation. NeurIPS 2025. https://arxiv.org/abs/2503.14905

[320] Kang et al. (2025). LEGION: Learning to Ground and Explain for Synthetic Image Detection. ICCV 2025. https://arxiv.org/abs/2503.15264

[321] Zhou et al. (2025). AIGI-Holmes: Towards Explainable and Generalizable AI-Generated Image Detection via Multimodal Large Language Models. ICCV 2025. https://arxiv.org/abs/2507.02664

[322] Park et al. (2026). VidGuard-R1: AI-Generated Video Detection and Explanation via Reasoning MLLMs and RL. ICLR 2026. https://arxiv.org/abs/2510.02282

[323] Tan et al. (2026). Veritas: Generalizable Deepfake Detection via Pattern-Aware Reasoning. ICLR 2026 (oral). https://arxiv.org/abs/2508.21048

[324] Zou et al. (2026). Multi-Agent Forensic Reasoning for Generalizable Deepfake Video Detection. arXiv preprint. https://arxiv.org/abs/2608.06865

[325] Zou et al. (2025). Survey on AI-Generated Media Detection: From Non-MLLM to MLLM. arXiv preprint. https://arxiv.org/abs/2502.05240

[326] Wang et al. (2020). ASVspoof 2019: A large-scale public database of synthesized, converted and replayed speech. Computer Speech & Language. https://arxiv.org/abs/1911.01601

[327] Liu et al. (2023). ASVspoof 2021: Towards Spoofed and Deepfake Speech Detection in the Wild. IEEE/ACM TASLP. https://arxiv.org/abs/2210.02437

[328] Wang et al. (2026). ASVspoof 5: Design, Collection and Validation of Resources for Spoofing, Deepfake, and Adversarial Attack Detection Using Crowdsourced Speech. Computer Speech & Language. https://arxiv.org/abs/2502.08857

[329] Jung et al. (2022). AASIST: Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention Networks. ICASSP 2022. https://arxiv.org/abs/2110.01200

[330] Tak et al. (2022). Automatic speaker verification spoofing and deepfake detection using wav2vec 2.0 and data augmentation. Odyssey 2022 (Speaker and Language Recognition Workshop). https://arxiv.org/abs/2202.12233

[331] Müller et al. (2022). Does Audio Deepfake Detection Generalize?. Interspeech 2022. https://arxiv.org/abs/2203.16263

[332] Xie et al. (2025). The Codecfake Dataset and Countermeasures for the Universally Detection of Deepfake Audio. IEEE TASLP. https://arxiv.org/abs/2405.04880

[333] Zhang et al. (2021). An Initial Investigation for Detecting Partially Spoofed Audio. Interspeech 2021. https://arxiv.org/abs/2104.02518

[334] Chen et al. (2025). Codec-Based Deepfake Source Tracing via Neural Audio Codec Taxonomy. Interspeech 2025. https://arxiv.org/abs/2505.12994

[335] Yi et al. (2023). Audio Deepfake Detection: A Survey. arXiv preprint. https://arxiv.org/abs/2308.14970

[336] Li et al. (2025). A Survey on Speech Deepfake Detection. ACM Computing Surveys. https://arxiv.org/abs/2404.13914

[337] Khalid et al. (2021). FakeAVCeleb: A Novel Audio-Video Multimodal Deepfake Dataset. NeurIPS 2021 Datasets and Benchmarks. https://arxiv.org/abs/2108.05080

[338] Cai et al. (2022). Do You Really Mean That? Content Driven Audio-Visual Deepfake Dataset and Multimodal Method for Temporal Forgery Localization. DICTA 2022. https://arxiv.org/abs/2204.06228

[339] Cai et al. (2024). AV-Deepfake1M: A Large-Scale LLM-Driven Audio-Visual Deepfake Dataset. ACM Multimedia 2024. https://arxiv.org/abs/2311.15308

[340] Feng et al. (2023). Self-Supervised Video Forensics by Audio-Visual Anomaly Detection. CVPR 2023. https://arxiv.org/abs/2301.01767

[341] Yan et al. (2025). A Sanity Check for AI-generated Image Detection. ICLR 2025. https://arxiv.org/abs/2406.19435

[342] Li et al. (2025). Is Artificial Intelligence Generated Image Detection a Solved Problem?. NeurIPS 2025 Datasets and Benchmarks. https://arxiv.org/abs/2505.12335

[343] Chandra et al. (2026). Deepfake-Eval-2024: A Multi-Modal In-the-Wild Benchmark of Deepfakes Circulated in 2024. CVPR 2026 Workshops. https://arxiv.org/abs/2503.02857

[344] Carlini and Farid (2020). Evading Deepfake-Image Detectors with White- and Black-Box Attacks. CVPR 2020 Workshops. https://arxiv.org/abs/2004.00622

[345] Saberi et al. (2024). Robustness of AI-Image Detectors: Fundamental Limits and Practical Attacks. ICLR 2024. https://arxiv.org/abs/2310.00076

[346] Lin et al. (2024). Preserving Fairness Generalization in Deepfake Detection. CVPR 2024. https://arxiv.org/abs/2402.17229

[347] Shao et al. (2023). Detecting and Grounding Multi-Modal Media Manipulation. CVPR 2023. https://arxiv.org/abs/2304.02556

[348] Liu et al. (2025). MMFakeBench: A Mixed-Source Multimodal Misinformation Detection Benchmark for LVLMs. ICLR 2025. https://arxiv.org/abs/2406.08772

[349] Sha et al. (2023). DE-FAKE: Detection and Attribution of Fake Images Generated by Text-to-Image Generation Models. ACM CCS 2023. https://arxiv.org/abs/2210.06998

[350] Fernandez et al. (2023). The Stable Signature: Rooting Watermarks in Latent Diffusion Models. ICCV 2023. https://arxiv.org/abs/2303.15435

[351] Wen et al. (2023). Tree-Ring Watermarks: Fingerprints for Diffusion Images that are Invisible and Robust. NeurIPS 2023. https://arxiv.org/abs/2305.20030

[352] San Roman et al. (2024). Proactive Detection of Voice Cloning with Localized Watermarking. ICML 2024. https://arxiv.org/abs/2401.17264

[353] Wen et al. (2015). Face Spoof Detection With Image Distortion Analysis. IEEE TIFS. https://doi.org/10.1109/TIFS.2015.2400395

[354] Boulkenafet et al. (2017). OULU-NPU: A Mobile Face Presentation Attack Database with Real-World Variations. FG 2017. https://doi.org/10.1109/FG.2017.77

[355] Liu et al. (2018). Learning Deep Models for Face Anti-Spoofing: Binary or Auxiliary Supervision. CVPR 2018. https://arxiv.org/abs/1803.11097

[356] Yu et al. (2020). Searching Central Difference Convolutional Networks for Face Anti-Spoofing. CVPR 2020. https://arxiv.org/abs/2003.04092

[357] Liu et al. (2019). Deep Tree Learning for Zero-shot Face Anti-Spoofing. CVPR 2019. https://arxiv.org/abs/1904.02860

[358] Jia et al. (2020). Single-Side Domain Generalization for Face Anti-Spoofing. CVPR 2020. https://arxiv.org/abs/2004.14043

[359] Wang et al. (2022). Domain Generalization via Shuffled Style Assembly for Face Anti-Spoofing. CVPR 2022. https://arxiv.org/abs/2203.05340

[360] Sun et al. (2023). Rethinking Domain Generalization for Face Anti-spoofing: Separability and Alignment. CVPR 2023. https://arxiv.org/abs/2303.13662

[361] Zhang et al. (2019). A Dataset and Benchmark for Large-scale Multi-modal Face Anti-spoofing. CVPR 2019. https://arxiv.org/abs/1812.00408

[362] Liu et al. (2021). CASIA-SURF CeFA: A Benchmark for Multi-modal Cross-ethnicity Face Anti-spoofing. WACV 2021. https://arxiv.org/abs/2003.05136

[363] Zhang et al. (2020). CelebA-Spoof: Large-Scale Face Anti-Spoofing Dataset with Rich Annotations. ECCV 2020. https://arxiv.org/abs/2007.12342

[364] Yu et al. (2023). Deep Learning for Face Anti-Spoofing: A Survey. IEEE TPAMI. https://arxiv.org/abs/2106.14948

[365] Srivatsan et al. (2023). FLIP: Cross-domain Face Anti-spoofing with Language Guidance. ICCV 2023. https://arxiv.org/abs/2309.16649

[366] Liu et al. (2024). CFPL-FAS: Class Free Prompt Learning for Generalizable Face Anti-spoofing. CVPR 2024. https://arxiv.org/abs/2403.14333

[367] Fang et al. (2024). Unified Physical-Digital Face Attack Detection. IJCAI 2024. https://arxiv.org/abs/2401.17699

[368] Yuan et al. (2024). Unified Physical-Digital Attack Detection Challenge. CVPR 2024 Workshops. https://arxiv.org/abs/2404.06211

[369] Zou et al. (2024). La-SoftMoE CLIP for Unified Physical-Digital Face Attack Detection. IJCB 2024. https://arxiv.org/abs/2408.12793

[370] Shi et al. (2025). SHIELD : An Evaluation Benchmark for Face Spoofing and Forgery Detection with Multimodal Large Language Models. Visual Intelligence. https://arxiv.org/abs/2402.04178

[371] Zhang et al. (2025). Interpretable Face Anti-Spoofing: Enhancing Generalization with Multimodal Large Language Models. AAAI 2025. https://arxiv.org/abs/2501.01720

[372] Wang et al. (2026). FaceShield: Explainable Face Anti-Spoofing with Multimodal Large Language Models. AAAI 2026. https://arxiv.org/abs/2505.09415

[373] Zhang et al. (2026). Harnessing Chain-of-Thought Reasoning in Multimodal Large Language Models for Face Anti-Spoofing. CVPR 2026. https://arxiv.org/abs/2506.01783

[374] Jiang et al. (2025). Exploring Task-Solving Paradigm for Generalized Cross-Domain Face Anti-Spoofing via Reinforcement Fine-Tuning. arXiv. https://arxiv.org/abs/2506.21895

[375] Ma et al. (2026). PA-FAS: Towards Interpretable and Generalizable Multimodal Face Anti-Spoofing via Path-Augmented Reinforcement Learning. AAAI 2026. https://arxiv.org/abs/2511.17927

[376] Li et al. (2026). UniShield: Unified Face Attack Detection via KG-Informed Multimodal Reasoning. arXiv. https://arxiv.org/abs/2605.08709

[377] Gonzalez-Sole et al. (2025). Are Foundation Models All You Need for Zero-shot Face Presentation Attack Detection?. FG 2025. https://arxiv.org/abs/2507.16393

[378] Sony et al. (2025). Benchmarking Foundation Models for Zero-Shot Biometric Tasks. arXiv. https://arxiv.org/abs/2505.24214

[379] Otroshi Shahreza et al. (2026). Foundation and Multimodal Large Language Models for Face Presentation and Morph Attack Detection. arXiv. https://arxiv.org/abs/2608.29802

[380] Otroshi Shahreza & Marcel (2025). Foundation Models and Biometrics: A Survey and Outlook. IEEE TIFS. https://doi.org/10.1109/TIFS.2025.3602233

[381] Venkatesh et al. (2020). Face Morphing Attack Generation & Detection: A Comprehensive Survey. IEEE Trans. Technology and Society. https://arxiv.org/abs/2011.02045

[382] Damer et al. (2023). MorDIFF: Recognition Vulnerability and Attack Detectability of Face Morphing Attacks Created by Diffusion Autoencoders. IWBF 2023. https://arxiv.org/abs/2302.01843

[383] Blasingame & Liu (2024). Leveraging Diffusion For Strong and High Quality Face Morphing Attacks. IEEE T-BIOM. https://arxiv.org/abs/2301.04218

[384] Caldeira et al. (2025). MADation: Face Morphing Attack Detection with Foundation Models. WACV 2025 Workshops. https://arxiv.org/abs/2501.03800

[385] Shekhawat et al. (2025). Towards Zero-Shot Differential Morphing Attack Detection with Multimodal Large Language Models. FG 2025. https://arxiv.org/abs/2505.15332

[386] Xu et al. (2024). Principles of Designing Robust Remote Face Anti-Spoofing Systems. arXiv. https://arxiv.org/abs/2406.03684

[387] Kurmankhojayev et al. (2025). Virtual camera detection: Catching video injection attacks in remote biometric systems. arXiv. https://arxiv.org/abs/2512.10653

[388] Sharif et al. (2016). Accessorize to a Crime: Real and Stealthy Attacks on State-of-the-Art Face Recognition. ACM CCS 2016. https://doi.org/10.1145/2976749.2978392

[389] Komkov & Petiushko (2020). AdvHat: Real-world adversarial attack on ArcFace Face ID system. ICPR 2020. https://arxiv.org/abs/1908.08705

[390] Yin et al. (2021). Adv-Makeup: A New Imperceptible and Transferable Attack on Face Recognition. IJCAI 2021. https://arxiv.org/abs/2105.03162

[391] Zolfi et al. (2022). Adversarial Mask: Real-World Universal Adversarial Attack on Face Recognition Model. ECML PKDD 2022. https://arxiv.org/abs/2111.10759

[392] Dong et al. (2019). Efficient Decision-based Black-box Adversarial Attacks on Face Recognition. CVPR 2019. https://arxiv.org/abs/1904.04433

[393] Li et al. (2023). Sibling-Attack: Rethinking Transferable Adversarial Attacks against Face Recognition. CVPR 2023. https://arxiv.org/abs/2303.12512

[394] Yang et al. (2020). RobFR: Benchmarking Adversarial Robustness on Face Recognition. arXiv. https://arxiv.org/abs/2007.04118

[395] Vakhshiteh et al. (2020). Adversarial Attacks against Face Recognition: A Comprehensive Study. arXiv. https://arxiv.org/abs/2007.11709

[396] Wang et al. (2024). A Survey on Physical Adversarial Attacks against Face Recognition Systems. arXiv. https://arxiv.org/abs/2410.16317

[397] Kilany & Mahfouz (2025). A comprehensive survey of deep face verification systems adversarial attacks and defense strategies. Scientific Reports. https://arxiv.org/abs/2611.33231

[398] Liu et al. (2024). Adv-Diffusion: Imperceptible Adversarial Face Identity Attack via Latent Diffusion Model. AAAI 2024. https://arxiv.org/abs/2312.11285

[399] Cao et al. (2024). Rethinking the Threat and Accessibility of Adversarial Attacks against Face Recognition Systems. arXiv. https://arxiv.org/abs/2407.08514

[400] Chen et al. (2017). Targeted Backdoor Attacks on Deep Learning Systems Using Data Poisoning. arXiv. https://arxiv.org/abs/1712.05526

[401] Liang et al. (2024). Poisoned Forgery Face: Towards Backdoor Attacks on Face Forgery Detection. ICLR 2024 (spotlight). https://arxiv.org/abs/2402.11473

[402] Hukkelås et al. (2019). DeepPrivacy: A Generative Adversarial Network for Face Anonymization. ISVC 2019. https://arxiv.org/abs/1909.04538

[403] Maximov et al. (2020). CIAGAN: Conditional Identity Anonymization Generative Adversarial Networks. CVPR 2020. https://arxiv.org/abs/2005.09544

[404] Hukkelås & Lindseth (2023). DeepPrivacy2: Towards Realistic Full-Body Anonymization. WACV 2023. https://arxiv.org/abs/2211.09454

[405] Barattin et al. (2023). Attribute-preserving Face Dataset Anonymization via Latent Code Optimization. CVPR 2023. https://arxiv.org/abs/2303.11296

[406] Klemp et al. (2023). LDFA: Latent Diffusion Face Anonymization for Self-driving Applications. CVPR 2023 Workshops. https://arxiv.org/abs/2302.08931

[407] Kung et al. (2025). Face Anonymization Made Simple. WACV 2025. https://arxiv.org/abs/2411.00762

[408] Yang et al. (2025). Beyond Inference Intervention: Identity-Decoupled Diffusion for Face Anonymization. arXiv. https://arxiv.org/abs/2510.24213

[409] Kung et al. (2026). NullFace: Training-Free Localized Face Anonymization. FG 2026. https://arxiv.org/abs/2503.08478

[410] Cao et al. (2025). Face De-identification: State-of-the-art Methods and Comparative Studies. IEEE Trans. Broadcasting. https://arxiv.org/abs/2411.09863

[411] Wei et al. (2026). Face De-Identification: A Domain-Centric Survey from Capture to Processing. IEEE TPAMI. https://arxiv.org/abs/2607.25926

[412] Shan et al. (2020). Fawkes: Protecting Privacy against Unauthorized Deep Learning Models. USENIX Security 2020. https://arxiv.org/abs/2002.08327

[413] Cherepanova et al. (2021). LowKey: Leveraging Adversarial Attacks to Protect Social Media Users from Facial Recognition. ICLR 2021. https://arxiv.org/abs/2101.07922

[414] Yang et al. (2021). Towards Face Encryption by Generating Adversarial Identity Masks. ICCV 2021. https://arxiv.org/abs/2003.06814

[415] Hu et al. (2022). Protecting Facial Privacy: Generating Adversarial Identity Masks via Style-robust Makeup Transfer. CVPR 2022. https://arxiv.org/abs/2203.03121

[416] Shamshad et al. (2023). CLIP2Protect: Protecting Facial Privacy using Text-Guided Makeup via Adversarial Latent Search. CVPR 2023. https://arxiv.org/abs/2306.10008

[417] Sun et al. (2024). DiffAM: Diffusion-based Adversarial Makeup Transfer for Facial Privacy Protection. CVPR 2024. https://arxiv.org/abs/2405.09882

[418] Liu et al. (2025). DiffProtect: Generate Adversarial Examples with Diffusion Models for Facial Privacy Protection. Pattern Recognition. https://arxiv.org/abs/2305.13625

[419] Radiya-Dixit et al. (2022). Data Poisoning Won't Save You From Facial Recognition. ICLR 2022. https://arxiv.org/abs/2106.14851

[420] Wenger et al. (2023). SoK: Anti-Facial Recognition Technology. IEEE S&P 2023. https://arxiv.org/abs/2112.04558

[421] Mi et al. (2022). DuetFace: Collaborative Privacy-Preserving Face Recognition via Channel Splitting in the Frequency Domain. ACM Multimedia 2022. https://arxiv.org/abs/2207.07340

[422] Mi et al. (2023). Privacy-Preserving Face Recognition Using Random Frequency Components. ICCV 2023. https://arxiv.org/abs/2308.10461

[423] Duong et al. (2020). Vec2Face: Unveil Human Faces from their Blackbox Features in Face Recognition. CVPR 2020. https://arxiv.org/abs/2003.06958

[424] Wang et al. (2026). DiffMI: Breaking Face Recognition Privacy via Diffusion-Driven Training-Free Model Inversion. IEEE TIFS. https://arxiv.org/abs/2504.18015

[425] Han et al. (2026). Realistic Face Reconstruction from Facial Embeddings via Diffusion Models. AAAI 2026. https://arxiv.org/abs/2602.13168

[426] Tömekçe et al. (2024). Private Attribute Inference from Images with Vision-Language Models. NeurIPS 2024. https://arxiv.org/abs/2404.10618

[427] Zhang et al. (2024). Multi-PA: A Multi-perspective Benchmark on Privacy Assessment for Large Vision-Language Models. arXiv. https://arxiv.org/abs/2412.19496

[428] Sun et al. (2025). MultiPriv: Benchmarking Individual-Level Privacy Reasoning in Vision-Language Models. arXiv. https://arxiv.org/abs/2511.16940

[429] Ruiz et al. (2020). Disrupting Deepfakes: Adversarial Attacks Against Conditional Image Translation Networks and Facial Manipulation Systems. arXiv (workshop paper). https://arxiv.org/abs/2003.01279

[430] Huang et al. (2022). CMUA-Watermark: A Cross-Model Universal Adversarial Watermark for Combating Deepfakes. AAAI 2022. https://arxiv.org/abs/2105.10872

[431] Wang et al. (2022). Anti-Forgery: Towards a Stealthy and Robust DeepFake Disruption Attack via Adversarial Perceptual-aware Perturbations. IJCAI 2022. https://arxiv.org/abs/2206.00477

[432] Salman et al. (2023). Raising the Cost of Malicious AI-Powered Image Editing. ICML 2023. https://arxiv.org/abs/2302.06588

[433] Liang et al. (2023). Adversarial Example Does Good: Preventing Painting Imitation from Diffusion Models via Adversarial Examples. ICML 2023. https://arxiv.org/abs/2302.04578

[434] Liang & Wu (2023). Mist: Towards Improved Adversarial Examples for Diffusion Models. arXiv. https://arxiv.org/abs/2305.12683

[435] Shan et al. (2023). Glaze: Protecting Artists from Style Mimicry by Text-to-Image Models. USENIX Security 2023. https://arxiv.org/abs/2302.04222

[436] Liu et al. (2024). MetaCloak: Preventing Unauthorized Subject-driven Text-to-image Diffusion-based Synthesis via Meta-learning. CVPR 2024. https://arxiv.org/abs/2311.13127

[437] Wang et al. (2024). SimAC: A Simple Anti-Customization Method for Protecting Face Privacy against Text-to-Image Synthesis of Diffusion Models. CVPR 2024. https://arxiv.org/abs/2312.07865

[438] Xue et al. (2024). Toward effective protection against diffusion based mimicry through score distillation. ICLR 2024. https://arxiv.org/abs/2311.12832

[439] Zhao et al. (2024). Can Protective Perturbation Safeguard Personal Data from Being Exploited by Stable Diffusion?. CVPR 2024. https://arxiv.org/abs/2312.00084

[440] Hönig et al. (2025). Adversarial Perturbations Cannot Reliably Protect Artists From Generative AI. ICLR 2025 (spotlight). https://arxiv.org/abs/2406.12027

[441] Song et al. (2025). IDProtector: An Adversarial Noise Encoder to Protect Against ID-Preserving Image Generation. CVPR 2025. https://arxiv.org/abs/2412.11638

[442] Jia et al. (2025). DLADiff: A Dual-Layer Defense Framework against Fine-Tuning and Zero-Shot Customization of Diffusion Models. arXiv. https://arxiv.org/abs/2511.19910

[443] Wang et al. (2025). Edit Away and My Face Will not Stay: Personal Biometric Defense against Malicious Generative Editing. CVPR 2025. https://arxiv.org/abs/2411.16832

[444] Peng et al. (2024). Protective Perturbations against Unauthorized Data Usage in Diffusion-based Image Generation. arXiv. https://arxiv.org/abs/2412.18791

[445] Ye et al. (2025). Evaluating Adversarial Protections for Diffusion Personalization: A Comprehensive Study. ICML 2025 Workshop (R2-FM). https://arxiv.org/abs/2507.03953

[446] Zhang et al. (2026). Adversarial Attacks for Good: A Survey of Proactive Protection across the Visual Content Lifecycle. arXiv. https://arxiv.org/abs/2608.04314

[447] Buolamwini & Gebru (2018). Gender Shades: Intersectional Accuracy Disparities in Commercial Gender Classification. FAT* 2018 (PMLR 81). https://proceedings.mlr.press/v81/buolamwini18a.html

[448] Wang & Deng (2020). Mitigate Bias in Face Recognition using Skewness-Aware Reinforcement Learning. CVPR 2020. https://arxiv.org/abs/1911.10692

[449] Hazirbas et al. (2021). Towards Measuring Fairness in AI: the Casual Conversations Dataset. IEEE T-BIOM. https://arxiv.org/abs/2104.02821

[450] Dooley et al. (2023). Rethinking Bias Mitigation: Fairer Architectures Make for Fairer Face Recognition. NeurIPS 2023. https://arxiv.org/abs/2210.09943

[451] Liang et al. (2023). Benchmarking Algorithmic Bias in Face Recognition: An Experimental Approach Using Synthetic Faces and Human Evaluation. ICCV 2023. https://arxiv.org/abs/2308.05441

[452] Terhörst et al. (2021). A Comprehensive Study on Face Recognition Biases Beyond Demographics. IEEE Trans. Technology and Society. https://arxiv.org/abs/2103.01592

[453] Yucer et al. (2023). Racial Bias within Face Recognition: A Survey. ACM Computing Surveys. https://arxiv.org/abs/2305.00817

[454] Kotwal & Marcel (2025). Review of Demographic Fairness in Face Recognition. IEEE T-BIOM. https://arxiv.org/abs/2502.02309

[455] Trinh & Liu (2021). An Examination of Fairness of AI Models for Deepfake Detection. IJCAI 2021. https://arxiv.org/abs/2105.00558

[456] Ju et al. (2024). Improving Fairness in Deepfake Detection. WACV 2024. https://arxiv.org/abs/2306.16635

[457] Ezeakunne et al. (2025). Data-Driven Fairness Generalization for Deepfake Detection. ICAART 2025. https://arxiv.org/abs/2412.16428

[458] Raji & Fried (2021). About Face: A Survey of Facial Recognition Evaluation. arXiv (AAAI 2020 workshop). https://arxiv.org/abs/2102.00813

[459] Whitney & Norman (2024). Real Risks of Fake Data: Synthetic Data, Diversity-Washing and Consent Circumvention. FAccT 2024. https://arxiv.org/abs/2405.01820

[460] Choi & Na (2024). Towards Machine Unlearning Benchmarks: Forgetting the Personal Identities in Facial Recognition Systems. AAAI 2024 Workshop (PPAI). https://arxiv.org/abs/2311.02240

[461] Dontsov et al. (2025). CLEAR: Character Unlearning in Textual and Visual Modalities. Findings of ACL 2025. https://arxiv.org/abs/2410.18057

[462] Gustafson et al. (2023). FACET: Fairness in Computer Vision Evaluation Benchmark. ICCV 2023. https://arxiv.org/abs/2309.00035

[463] Jeon et al. (2025). AdvPaint: Protecting Images from Inpainting Manipulation via Adversarial Attention Disruption. ICLR 2025. https://arxiv.org/abs/2503.10081

[464] Ozden et al. (2026). DiffVax: Optimization-Free Image Immunization Against Diffusion-Based Editing. ICLR 2026. https://arxiv.org/abs/2411.17957
