# draw.io styles

Style strings for the XML on routes A and B. Each type has one style and one size, so a figure never mixes sizes within a shape. `assets/example-retrieval.drawio` uses every entry below.

## Node styles

| Type | Size | Style |
| --- | --- | --- |
| `process`, `model` | 120 x 60 | `rounded=1;whiteSpace=wrap;html=1;` |
| `store` | 120 x 80 | `shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=15;` |
| `data` | 120 x 60 | `shape=parallelogram;perimeter=parallelogramPerimeter;whiteSpace=wrap;html=1;fixedSize=1;` |
| `decision` | 120 x 80 | `rhombus;whiteSpace=wrap;html=1;` |
| `external` | 120 x 60 | `rounded=0;whiteSpace=wrap;html=1;dashed=1;` |
| `actor` | 60 x 60 | `ellipse;whiteSpace=wrap;html=1;aspect=fixed;` |

Heights are 60 or 80 so every node centres on an 80 px slot without leaving the 10 px grid; a 60 px node sits 10 px below the slot's top. Append the role's fill and stroke to each style. Icons from `search_shapes` keep the icon's own style; give them the same 60 x 60 footprint and the label below (`verticalLabelPosition=bottom;verticalAlign=top;`).

## Palette

draw.io's default palette, so a user restyling in the editor lands on the same colours.

| Name | Append to style |
| --- | --- |
| blue | `fillColor=#dae8fc;strokeColor=#6c8ebf;` |
| green | `fillColor=#d5e8d4;strokeColor=#82b366;` |
| orange | `fillColor=#ffe6cc;strokeColor=#d79b00;` |
| red | `fillColor=#f8cecc;strokeColor=#b85450;` |
| purple | `fillColor=#e1d5e7;strokeColor=#9673a6;` |
| yellow | `fillColor=#fff2cc;strokeColor=#d6b656;` |
| grey | `fillColor=#f5f5f5;strokeColor=#666666;` |

## Groups

`rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#666666;dashed=1;container=1;collapsible=0;verticalAlign=top;align=left;fontStyle=1;spacingLeft=8;spacingTop=2;`

Children carry `parent="group-id"` and coordinates relative to the group. Inner padding 20 px, 50 px from the group's top to the first slot so the label clears it.

## Edges

`edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;endArrow=block;endFill=1;strokeColor=#666666;`

Edges carry `source` and `target` ids and `<mxGeometry relative="1" as="geometry"/>`. A dangling edge (missing `source` or `target`) fails the lint because it drifts when a node moves. An edge's parent is the innermost container holding both ends: the group when both nodes share one, layer `1` otherwise. ELK and draw.io read an edge's points in its parent's frame, so an edge parented further out than its ends lays out in the wrong place. An edge carrying absolute waypoints is parented to layer `1`, since its points are page coordinates.

## Legend

One `text;` cell per role, 80 x 30, stacked at 40 px spacing in the top-right:

`text;html=1;align=center;verticalAlign=middle;fontSize=11;` plus the role's fill and stroke.

The lint excludes `text;` cells from the node count, so a legend never consumes node budget.

## Spacing

- Grid 10 px (`gridSize="10"` on `mxGraphModel`).
- 40 px between nodes in a row, 40 px between rows, 40 px between groups.
- Node ids equal the spec ids; group ids are `g-` plus the spec id. Stable ids let a later patch find its cell.

## File skeleton

```xml
<mxfile host="app.diagrams.net" type="device">
  <diagram id="NAME" name="NAME">
    <mxGraphModel dx="1000" dy="600" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="850" pageHeight="400" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        <!-- groups, then nodes, then edges, then legend -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

Write the model uncompressed. draw.io opens both forms, and uncompressed XML diffs in git.
