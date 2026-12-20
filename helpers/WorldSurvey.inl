// Collect original positions before translucent and water surfaces leave
// the shadow pass. This is the text stream read by inspectscene.py.
if (sunPass && SDL_GetNumberProperty(SDL_GetGlobalProperties(), "take", 0) == 4 &&
    appearance.label[0] && appearance.label[0] != '@' && appearance.label[0] != '~' &&
    !meshGroup.vertices.empty()) {
    static FILE* survey = []() -> FILE* {
        FILE* out = fopen("world-27000.txt", "w");
        if (out) fprintf(out, "1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1\n");
        return out;
    }();
    if (survey) {
        const auto c = appearance.color;
        fprintf(survey, "%s|%s|%02x%02x%02x%02x|", appearance.label, appearance.paint, c.r, c.g, c.b, c.a);
        for (const auto& row : worldMatrix)
            for (float x : row) fprintf(survey, "%g ", x);
        fprintf(survey, "|");
        for (const auto& v : meshGroup.vertices)
            fprintf(survey, "%.4f %.4f %.4f ", v.position.x, v.position.y, v.position.z);
        fprintf(survey, "|");
        for (auto i : meshGroup.indices) fprintf(survey, "%u ", unsigned(i));
        fprintf(survey, "\n");
        fflush(survey);
    }
}
