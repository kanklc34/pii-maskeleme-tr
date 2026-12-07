// pm.bundle.js bu dosyadan üretildi: npm i prosemirror-state prosemirror-view prosemirror-model prosemirror-schema-basic esbuild; npx esbuild pm.kaynak.js --bundle --outfile=pm.bundle.js
import {EditorState} from "prosemirror-state"
import {EditorView} from "prosemirror-view"
import {Schema, DOMParser} from "prosemirror-model"
import {schema} from "prosemirror-schema-basic"
const view = new EditorView(document.querySelector("#pm"), {state: EditorState.create({schema})})
window.pmMetin = () => view.state.doc.textBetween(0, view.state.doc.content.size, "\n")
