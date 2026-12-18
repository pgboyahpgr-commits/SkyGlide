// Single-use, CPU-only classifier. This executable cannot initiate any action.
// The host sends one line on stdin and independently validates the draft.
#include "llama.h"
#include <algorithm>
#include <iostream>
#include <memory>
#include <string>
#include <thread>

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#endif

namespace {
constexpr char intents[] = R"GRAM(intent ::= "\"" ("notepad" | "calculator" | "pictures" | "downloads" | "documents" | "left" | "right" | "center" | "maximize" | "restore" | "scrollup" | "scrolldown" | "zoomin" | "zoomout" | "resetzoom") "\""
)GRAM";
std::string grammar(int count) {
    // Reject is always legal. A non-empty response has exactly one ID per
    // original clause, with meaning still checked by the review pane.
    std::string rule = R"GRAM(root ::= "{\"steps\":[" (intent)GRAM";
    for (int i = 1; i < count; ++i) rule += R"GRAM( "," intent)GRAM";
    return rule + R"GRAM()? "]}"
)GRAM" + intents;
}

bool requestCharacter(unsigned char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
           c == ' ' || c == ',' || c == '.' || c == '\'' || c == '?' || c == '!' || c == '-';
}

int classify(const char * path, int clauses) {
    if (clauses < 1 || clauses > 4) return 2;
    char input[282]{};
    if (!std::cin.getline(input, sizeof(input))) return 2;
    const std::string request(input);
    if (request.empty() || request.size() > 280 ||
        request.size() + 1 != static_cast<size_t>(std::cin.gcount()) ||
        !std::all_of(request.begin(), request.end(), requestCharacter)) return 2;

    llama_log_set([](ggml_log_level, const char *, void *) {}, nullptr);
    llama_backend_init();
    struct Backend { ~Backend() { llama_backend_free(); } } backend;
    auto modelParams = llama_model_default_params();
    modelParams.n_gpu_layers = 0;
    std::unique_ptr<llama_model, decltype(&llama_model_free)> model(
        llama_model_load_from_file(path, modelParams), llama_model_free);
    if (!model) return 3;
    auto contextParams = llama_context_default_params();
    contextParams.n_ctx = 1024;
    contextParams.n_batch = 512;
    contextParams.n_ubatch = 256;
    // Parallelize only ingestion of the prompt on machines with headroom.
    // Token-by-token decoding stays on one thread alongside the microphone.
    contextParams.n_threads = 1;
    contextParams.n_threads_batch = std::thread::hardware_concurrency() >= 4 ? 2 : 1;
    std::unique_ptr<llama_context, decltype(&llama_free)> context(
        llama_init_from_model(model.get(), contextParams), llama_free);
    if (!context) return 3;
    const auto * vocab = llama_model_get_vocab(model.get());
    std::unique_ptr<llama_sampler, decltype(&llama_sampler_free)> sampler(
        llama_sampler_chain_init(llama_sampler_chain_default_params()), llama_sampler_free);
    if (!sampler) return 3;
    const auto rules = grammar(clauses);
    auto * constraint = llama_sampler_init_grammar(vocab, rules.c_str(), "root");
    if (!constraint) return 3;
    llama_sampler_chain_add(sampler.get(), constraint);
    llama_sampler_chain_add(sampler.get(), llama_sampler_init_greedy());

    const std::string prompt =
        "<|im_start|>system\n"
        "Map every navigation clause in order to an exact ID, or use empty steps if unsupported. "
        "Apps and folders: notepad calculator pictures downloads documents. "
        "Window actions: left right center maximize restore. "
        "Page actions: scroll up=scrollup, scroll down=scrolldown, zoom in=zoomin, zoom out=zoomout, normal zoom=resetzoom. "
        "Open calc then snap right => {\"steps\":[\"calculator\",\"right\"]}. "
        "Scroll down => {\"steps\":[\"scrolldown\"]}.<|im_end|>\n"
        "<|im_start|>user\n" + request + "<|im_end|>\n<|im_start|>assistant\n";
    llama_token tokens[512];
    const int count = llama_tokenize(vocab, prompt.c_str(), static_cast<int>(prompt.size()),
                                    tokens, 512, false, true);
    if (count <= 0 || llama_decode(context.get(), llama_batch_get_one(tokens, count))) return 4;
    std::string out;
    for (int i = 0; i < 48; ++i) {
        auto tok = llama_sampler_sample(sampler.get(), context.get(), -1);
        if (llama_vocab_is_eog(vocab, tok)) {
            if (out.empty() || out.back() != '}') return 4;
            std::cout << out;
            return std::cout ? 0 : 4;
        }
        char piece[64];
        const int n = llama_token_to_piece(vocab, tok, piece, sizeof(piece), 0, false);
        if (n <= 0 || out.size() + static_cast<size_t>(n) > 128) return 4;
        out.append(piece, n);
        if (llama_decode(context.get(), llama_batch_get_one(&tok, 1))) return 4;
    }
    return 4;
}
}

#ifdef _WIN32
int wmain(int argc, wchar_t ** argv) {
    if (argc != 3 || argv[2][0] == 0 || argv[2][1] != 0) return 2;
    const int size = WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, argv[1], -1, nullptr, 0, nullptr, nullptr);
    if (size <= 1) return 2;
    std::string path(size, '\0');
    if (!WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, argv[1], -1, path.data(), size, nullptr, nullptr)) return 2;
    return classify(path.c_str(), argv[2][0] - L'0');
}
#else
int main(int argc, char ** argv) {
    return argc == 3 && argv[2][0] && !argv[2][1] ? classify(argv[1], argv[2][0] - '0') : 2;
}
#endif
