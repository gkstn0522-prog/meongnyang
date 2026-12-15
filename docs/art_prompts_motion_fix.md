# 동작 시트 수정용 프롬프트

검수 결과: 강아지 1~8번 시트는 걷기1·2, 달리기1·2가 거의 같은 그림. 고양이 1~5번 시트는 걷기1·2만 같음(달리기는 정상). 9번 시트(D49, D50, MIX)는 정상.

## A. 강아지 (시트 1~8 각각, 기존 시트를 첨부하고 사용)

```
Edit the attached sprite sheet. Keep the exact same layout, labels, characters, art style, colors, size and facing direction (all facing right, side view).
Keep the "Eating" and "Pooping" columns exactly as they are. Redraw ONLY the first four columns so that each pair shows clearly DIFFERENT leg positions, like two frames of an animation:

- Walk 1 (contact pose): legs spread wide apart like an upside-down V. The front leg nearest the viewer reaches far FORWARD, the hind leg nearest the viewer stretches far BACK. All four paws on the ground.
- Walk 2 (passing pose): the opposite. The front leg nearest the viewer is pulled BACK under the chest, the hind leg nearest the viewer steps FORWARD under the belly, so the near legs almost cross under the body. One front paw lifted off the ground. Body 3% higher than in Walk 1.
- Run 1 (stretched pose): fully airborne, body long and low. Both front legs stretched straight FORWARD, both hind legs stretched straight BACK. Ears and tail blown backward.
- Run 2 (gathered pose): body short and arched like a ball. All four legs tucked together UNDER the belly, front paws and hind paws almost touching. Hind paws on the ground pushing off.

Walk 1 and Walk 2 must not look alike. Run 1 and Run 2 must not look alike. Do not change the head, ear shape, coat color or markings of any breed between columns. White background in each cell, soft shadow under the feet, no extra objects.
```

시트별로 위 프롬프트 끝에 덧붙일 문장:

- 시트 1: `Row D01 Maltese: keep long drooping ears in the Run columns (no upright ears).`
- 시트 4: `Row D20 Samoyed: keep upright pointed ears in the Run columns (currently drawn with floppy ears).`
- 시트 5: `Row D26 Pekingese: the Run columns currently show the wrong dog (a Jack Russell). Redraw them as the same cream long-haired flat-faced Pekingese as in its Walk columns. Row D29 Boston Terrier: keep upright ears in the Pooping column.`
- 시트 6: `Row D31 Doberman: keep upright pointed ears in the Eating and Pooping columns.`
- 시트 2: `Row D12 Shiba Inu: keep upright pointed ears in the Eating column.`

## B. 고양이 (시트 1~5 각각, 기존 시트를 첨부하고 사용)

```
Edit the attached sprite sheet. Keep the exact same layout, labels, characters, art style, colors, size and facing direction (all facing right, side view).
Keep the Run 1, Run 2, Eating and Pooping columns exactly as they are. Redraw ONLY the first two columns so that they show clearly DIFFERENT leg positions, like two frames of a walk animation:

- Walk 1 (contact pose): legs spread wide apart like an upside-down V. The front leg nearest the viewer reaches far FORWARD, the hind leg nearest the viewer stretches far BACK. All four paws on the ground. Tail raised.
- Walk 2 (passing pose): the opposite. The front leg nearest the viewer is pulled BACK under the chest, the hind leg nearest the viewer steps FORWARD under the belly, so the near legs almost cross under the body. One front paw lifted off the ground. Body 3% higher, tail curved the other way.

Walk 1 and Walk 2 must not look alike. Do not change the head, coat color or markings between columns. White background in each cell, soft shadow under the feet, no extra objects.
```
