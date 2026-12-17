// C boundary between the Zig-built desktop and the MSVC-built CPU recognizer.
// Only the caller owns the input samples, result storage and cancellation token.
#include "whisper.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <memory>
#include <string>
#include <thread>
#include <vector>

#define API extern "C" __declspec(dllexport)
API whisper_context* sky_open(const wchar_t* path) noexcept {
    try {
        std::unique_ptr<FILE, decltype(&fclose)> file(_wfopen(path, L"rb"), fclose);
        if (!file || fseek(file.get(), 0, SEEK_END)) return nullptr;
        const long bytes = ftell(file.get());
        if (bytes <= 0 || bytes > 64000000 || fseek(file.get(), 0, SEEK_SET)) return nullptr;
        std::vector<char> model(bytes);
        if (fread(model.data(), 1, bytes, file.get()) != size_t(bytes)) return nullptr;
        auto options = whisper_context_default_params();
        options.use_gpu = false;
        return whisper_init_from_buffer_with_params(model.data(), model.size(), options);
    } catch (...) { return nullptr; }
}
API void sky_close(whisper_context* ctx) { whisper_free(ctx); }

// -1 failed, 0 no usable speech, 1 draft, 2 recognized. Confidence heuristics
// only downgrade an utterance. They never authorize a desktop action.
API int sky_decode(whisper_context* ctx, const short* samples, int n, const char* language,
                   char* result, int capacity, bool (*cancel)(void*), void* turn) noexcept {
    if (!ctx || !samples || !result || n < 1600 || n > 240000 || capacity < 2) return -1;
    result[0] = 0;
    try {
        std::vector<float> pcm(n);
        int peak = 0;
        for (int i = 0; i < n; i++) peak = std::max(peak, std::abs(int(samples[i])));
        if (peak < 160) return 0;
        const float scale = std::min(4.f, 28000.f / peak) / 32768.f;
        for (int i = 0; i < n; i++) pcm[i] = samples[i] * scale;

        auto p = whisper_full_default_params(WHISPER_SAMPLING_GREEDY);
        p.n_threads = std::clamp(std::thread::hardware_concurrency(), 1u, 4u);
        // Most commands fit in a few seconds. Skip the trailing silence in
        // Whisper's 30-second encoder window on short clips.
        if (n <= 96000) p.audio_ctx = 512;
        p.language = language;
        p.no_context = true;
        p.no_timestamps = true;
        p.single_segment = true;
        p.suppress_nst = true;
        p.print_progress = p.print_realtime = p.print_timestamps = p.print_special = false;
        p.temperature_inc = 0;
        p.greedy.best_of = 1;
        p.abort_callback = cancel;
        p.abort_callback_user_data = turn;
        if (whisper_full(ctx, p, pcm.data(), n)) return -1;
        if (whisper_full_n_segments(ctx) != 1) return 0;
        const float noise = whisper_full_get_segment_no_speech_prob(ctx, 0);
        if (!std::isfinite(noise) || noise > .6f) return 0;
        const char* output = whisper_full_get_segment_text(ctx, 0);
        if (!output || !*output || strlen(output) >= size_t(capacity)) return 0;
        int tokens = 0;
        double total = 0;
        for (int i = 0; i < whisper_full_n_tokens(ctx, 0); ++i) {
            if (whisper_full_get_token_id(ctx, 0, i) >= whisper_token_eot(ctx)) continue;
            const float prob = whisper_full_get_token_p(ctx, 0, i);
            if (!std::isfinite(prob)) return 0;
            total += prob;
            tokens++;
        }
        if (!tokens) return 0;
        memcpy(result, output, strlen(output) + 1);
        return noise < .25f && total / tokens >= .70 ? 2 : 1;
    } catch (...) { return -1; }
}
