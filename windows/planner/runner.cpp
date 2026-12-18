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
constexpr char grammar[] = R"GRAM(root ::= "{\"steps\":[" (intent ("," intent){0,3})? "]}"
intent ::= "\"" ("notepad" | "calculator" | "pictures" | "downloads" | "documents" | "left" | "right" | "center" | "maximize" | "restore" | "scrollup" | "scrolldown" | "zoomin" | "zoomout" | "resetzoom") "\""
)GRAM";

bool requestCharacter(unsigned char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
           c == ' ' || c == ',' || c == '.' || c == '\'' || c == '?' || c == '!' || c == '-';
}

int classify(const char * path) {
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
    contextParams.n_threads = contextParams.n_threads_batch =
        static_cast<int>(std::clamp(std::thread::hardware_concurrency(), 1u, 4u));
    std::unique_ptr<llama_context, decltype(&llama_free)> context(
        llama_init_from_model(model.get(), contextParams), llama_free);
    if (!context) return 3;
    const auto * vocab = llama_model_get_vocab(model.get());
    std::unique_ptr<llama_sampler, decltype(&llama_sampler_free)> sampler(
        llama_sampler_chain_init(llama_sampler_chain_default_params()), llama_sampler_free);
    if (!sampler) return 3;
    auto * constraint = llama_sampler_init_grammar(vocab, grammar, "root");
    if (!constraint) return 3;
    llama_sampler_chain_add(sampler.get(), constraint);
    llama_sampler_chain_add(sampler.get(), llama_sampler_init_greedy());

    const std::string prompt =
        "<|im_start|>system\n"
        "Classify affirmative desktop navigation only. Return one JSON object with steps, "
        "an ordered array of exact IDs. Empty steps for anything unsupported or ambiguous. "
        "IDs: notepad (text editor), calculator (calc), pictures, downloads, documents, "
        "left (snap current window left), right (snap current window right), center (window), "
        "maximize (window), restore (window), scrollup, scrolldown, zoomin, zoomout, resetzoom. "
        "Example: open calculator then position it on the right => {\"steps\":[\"calculator\",\"right\"]}. "
        "Keep the order. Do not explain or repeat the input.<|im_end|>\n"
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
    if (argc != 2) return 2;
    const int size = WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, argv[1], -1, nullptr, 0, nullptr, nullptr);
    if (size <= 1) return 2;
    std::string path(size, '\0');
    if (!WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, argv[1], -1, path.data(), size, nullptr, nullptr)) return 2;
    return classify(path.c_str());
}
#else
int main(int argc, char ** argv) { return argc == 2 ? classify(argv[1]) : 2; }
#endif
