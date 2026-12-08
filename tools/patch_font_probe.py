import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
s = p.read_text(encoding="utf-8", errors="replace")

if "case 'F'" not in s:
    anchor = '} else if (!strcmp(cmd, "i")) {'
    add = '''} else if (!strcmp(cmd, "F")) {
    // 字体自检：确认 lv_font_cn16 到底能不能取到汉字字形
    const lv_font_t *f = &lv_font_cn16;
    Serial.printf("[font] %s line_h=%d base=%d cmaps=%d\\n", f->get_glyph_dsc ? "ok" : "null",
                  f->line_height, f->base_line, (int)f->dsc->cmap_num);
    const lv_font_fmt_txt_cmap_t *c = &f->dsc->cmaps[0];
    Serial.printf("[font] cmap0 range_start=0x%X range_len=%d glyph_id_start=%d list_len=%d type=%d\\n",
                  (unsigned)c->range_start, (int)c->range_length, (int)c->glyph_id_start,
                  (int)c->list_length, (int)c->type);
    const int32_t probe[] = {0x6811, 0x8102, 0x59D4, 0x6258, 0x0041, 0x0031};
    for (int i = 0; i < 6; i++) {
      lv_font_glyph_dsc_t d;
      lv_memzero(&d, sizeof(d));
      bool ok = lv_font_get_glyph_dsc(f, &d, (uint32_t)probe[i], 0);
      Serial.printf("[font] U+%04X ok=%d adv=%d box=%dx%d ofs=%d,%d\\n", (unsigned)probe[i],
                    (int)ok, (int)d.adv_w, (int)d.box_w, (int)d.box_h, (int)d.ofs_x, (int)d.ofs_y);
    }
  '''
    s = s.replace(anchor, add + anchor, 1)
    p.write_text(s, encoding="utf-8")
    print("patched: F command font probe")
else:
    print("already patched")
