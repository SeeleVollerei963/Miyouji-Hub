package com.seele.agest;

import android.app.Activity;
import android.content.SharedPreferences;
import android.widget.ImageView;
import android.widget.TextView;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.lang.ref.WeakReference;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;

/** Lightweight realtime weather refresher; no Kotlin coroutine dependencies. */
public final class WeatherRefresh {
    private static WeakReference<Activity> ref;
    private static volatile boolean started;

    public static void attach(Activity activity) {
        ref = new WeakReference<>(activity);
        if (started) return;
        started = true;
        Thread t = new Thread(() -> {
            while (true) {
                try {
                    Activity a = ref.get();
                    if (a != null) refresh(a);
                } catch (Throwable ignored) {
                }
                try {
                    Thread.sleep(10 * 60 * 1000L);
                } catch (InterruptedException e) {
                    return;
                }
            }
        }, "seele-weather");
        t.setDaemon(true);
        t.start();
    }

    private static void refresh(Activity activity) {
        SharedPreferences sp = activity.getSharedPreferences("seele", 0);
        String city = sp.getString("weather_city", "兰州");
        if (city == null || city.trim().isEmpty()) city = "兰州";
        final Report report = fetch(city);
        if (report == null) return;
        final String summary = city + " " + report.temp + "°C";
        sp.edit().putString("weather_summary", summary).putString("weather_code", report.code).apply();
        final Activity a = ref.get();
        if (a == null) return;
        a.runOnUiThread(() -> {
            try {
                int textId = a.getResources().getIdentifier("tvWeatherStatus", "id", a.getPackageName());
                if (textId != 0) {
                    TextView tv = a.findViewById(textId);
                    if (tv != null) tv.setText(summary);
                }
                int iconId = a.getResources().getIdentifier("weatherIcon", "id", a.getPackageName());
                int drawable = a.getResources().getIdentifier(
                        iconName(report.code), "drawable", a.getPackageName());
                if (iconId != 0 && drawable != 0) {
                    ImageView iv = a.findViewById(iconId);
                    if (iv != null) iv.setImageResource(drawable);
                }
            } catch (Throwable ignored) {
            }
        });
    }

    private static String iconName(String code) {
        int c;
        try {
            c = Integer.parseInt(code);
        } catch (Throwable e) {
            return "ic_weather_cloud";
        }
        if (c == 113) return "ic_weather_sun";
        if (c == 116) return "ic_weather_cloud";
        if (c == 119 || c == 122) return "ic_weather_cloud";
        if (c == 143 || c == 248 || c == 260) return "ic_weather_fog";
        if (c == 200 || c == 386 || c == 389 || c == 392 || c == 395) return "ic_weather_thunder";
        if ((c >= 179 && c <= 230) || (c >= 320 && c <= 338) || c == 368 || c == 371) {
            return "ic_weather_snow";
        }
        if ((c >= 176 && c <= 185) || (c >= 263 && c <= 314) || (c >= 353 && c <= 359)) {
            return "ic_weather_rain";
        }
        return "ic_weather_cloud";
    }

    private static Report fetch(String city) {
        HttpURLConnection c = null;
        try {
            String q = URLEncoder.encode(city, "UTF-8");
            URL url = new URL("https://wttr.in/" + q + "?format=j1&lang=zh");
            c = (HttpURLConnection) url.openConnection();
            c.setConnectTimeout(8000);
            c.setReadTimeout(8000);
            c.setRequestProperty("User-Agent", "SeeleAgest/1.0");
            if (c.getResponseCode() != 200) return null;
            BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream(), "UTF-8"));
            StringBuilder sb = new StringBuilder();
            String line;
            while ((line = r.readLine()) != null) sb.append(line);
            r.close();
            JSONObject root = new JSONObject(sb.toString());
            JSONArray cur = root.optJSONArray("current_condition");
            if (cur == null || cur.length() == 0) return null;
            JSONObject now = cur.getJSONObject(0);
            String temp = now.optString("temp_C", "");
            if (temp.isEmpty()) return null;
            return new Report(temp, now.optString("weatherCode", ""));
        } catch (Throwable e) {
            return null;
        } finally {
            if (c != null) c.disconnect();
        }
    }

    private static final class Report {
        final String temp;
        final String code;

        Report(String temp, String code) {
            this.temp = temp;
            this.code = code;
        }
    }
}
