package com.fongmi.android.tv.api.config;

import android.text.TextUtils;

import com.fongmi.android.tv.App;
import com.fongmi.android.tv.utils.Notify;
import com.github.catvod.utils.Crypto;
import com.github.catvod.utils.Path;

import java.io.File;
import java.nio.charset.StandardCharsets;

final class ConfigCache {

    private static final String TIP = "接口拉取失败，已使用上次保存的配置";

    private ConfigCache() {
    }

    static void save(int type, String url, String text) {
        if (TextUtils.isEmpty(url) || TextUtils.isEmpty(text)) return;
        try {
            Path.writeAtomically(file(type, url), text.getBytes(StandardCharsets.UTF_8));
        } catch (Exception ignored) {
        }
    }

    static String read(int type, String url) {
        if (TextUtils.isEmpty(url)) return "";
        String text = Path.read(file(type, url));
        return text == null ? "" : text;
    }

    static void used() {
        App.post(() -> Notify.show(TIP));
    }

    private static File file(int type, String url) {
        return Path.files("config_" + type + "_" + Crypto.md5(url));
    }
}
