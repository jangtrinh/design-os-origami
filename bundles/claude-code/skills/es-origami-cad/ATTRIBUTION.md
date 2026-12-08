# Attribution and provenance

| Source | Use here | Permission / provenance treatment |
| --- | --- | --- |
| [Hairline](https://github.com/lucasmarkes/hairline), `skills/hairline-create/` | Tool-product workflow pattern: small router, judgment in Markdown, mechanical validation and visual check | MIT; Copyright (c) 2026 Lucas Marques; pattern adapted, no engine/code copied |
| [Hairline license](https://github.com/lucasmarkes/hairline/blob/main/LICENSE) | Copyright and permission terms below | MIT permission notice retained |
| [Three.js r128](https://github.com/mrdoob/three.js/tree/r128) | Existing viewer renderer; pinned cache for offline captures | [MIT](https://github.com/mrdoob/three.js/blob/r128/LICENSE); renderer is a separate dependency, not bundled in this skill |
| [Origami construction](https://langorigami.com/article/huzita-justin-axioms/) | Historical Huzita/Justin/Hatori construction terminology | Attribution/reference only; no prose, illustrations or datasets copied |
| Kawasaki, Maekawa & Big-Little-Big ([arXiv:1601.02727](https://arxiv.org/pdf/1601.02727)) | Local flat-foldability conditions (Hull survey citing Demaine & O'Rourke 2007) | Mathematical attribution backed by frozen capture (`sha256:8df368e004e1b5eccce3de6d10e285c3b001d70d02c47f2bf7cfe68128485e4f`, `knowledge/crease-pattern-verification-limits.md`) |
| Robert J. Lang, [TreeMaker 4.0](https://www.langorigami.com/wp-content/uploads/2015/09/TreeMkr40.pdf) | Uniaxial tree-theory / circle-packing design frame for figurative bases | Reference attribution backed by frozen capture (`knowledge/tree-theory-uniaxial-bases.md`) |
| Erik D. Demaine et al. (Demaine, Demaine, Huffman, Koschitz, Tachi) | Coupled bending-crease equilibria & developable curved-crease surface limits | Mathematical attribution only (`knowledge/curved-crease-and-nonrigid-surfaces.md`); no copied proofs or artwork |
| Tomohiro Tachi (*Rigid Origami Simulator*) | Piecewise-planar rigid-foldable crease pattern kinematics boundary | Attribution/reference only (`knowledge/curved-crease-and-nonrigid-surfaces.md`); independent stdlib implementation |
| [Khronos glTF 2.0 Specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) | Right-handed `+Y` up coordinate handover (`0.001x` meter scaling), `KHR_materials_clearcoat`, `KHR_materials_sheen` | Official open specification reference for Runtime 1 -> Runtime 2 export |
| [ASWF MaterialX](https://materialx.org/) & [OpenPBR Surface](https://academysoftwarefoundation.github.io/OpenPBR/) / Blender Principled BSDF | Portable paperboard lookdev shader contract (`Paper_Face_Print`, `Paper_Back_Liner`, `CutEdge_Board`) | Open standard attribution for optional Runtime 2 Cycles bridge (`scripts/studio_bridge/render_carton.py`) |
| Clean-Room 102-Specimen Taxonomy (`src/origami_cad/specimen_catalog.py`) | Parametric generators for 102 packaging styles across Shopping Bags, Rigid Boxes, Folding Boxes, and Gift Card Carriers | Clean-room mathematical synthesis from open structural conventions; zero proprietary dielines, prose, or photography copied |
| [FEFCO](https://www.fefco.org/technical-information/fefco-code) | Style names for existing source-derived carton families | Names/reference only; no licensed standard drawings reproduced |
| [ECMA](https://www.ecma.org/) | Folding-carton terminology | Names/reference only; no licensed standard drawings reproduced |
| [Claude Code plugin reference](https://code.claude.com/docs/en/plugins-reference) | Manifest placement and local plugin guide | Official documentation used as interface reference; no copied engine or documentation body |
| [OpenAI plugin reference](https://developers.openai.com/plugins/build/plugins) | Portable Codex manifest and marketplace schema | Official documentation used as interface reference |
| [Gemini CLI extension reference](https://geminicli.com/docs/extensions/reference/) | Local extension manifest/configuration | Official documentation used as interface reference |
| [Grok Build plugin guide](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/09-plugins.md) | Local package, trust, discovery and management commands | Official repository interface reference; no runtime code copied |
| [MCP local-server guide](https://modelcontextprotocol.io/docs/2026-07-28/develop/connect-local-servers) | Desktop setup and verification boundaries | Official interface reference |
| [Cursor MCP guide](https://cursor.com/docs/mcp) | Local MCP configuration location | Official interface reference |
| [MCP stdio](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports) and [lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle) | Newline JSON-RPC, negotiation, lifecycle and cancellation boundaries | Official specification reference; no copied runtime code |
| [Playwright](https://github.com/microsoft/playwright) | User-provisioned browser automation dependency | Apache2.0; not bundled with the product or skill |

Mathematical equations are explanatory domain knowledge, not independent
verification of this implementation. Legacy material constants and stronger
foldability/production claims are not promoted to measured facts. No new topic
knowledge store or standalone knowledge-builder content is created here.

## Hairline permission notice

MIT License

Copyright (c) 2026 Lucas Marques

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
