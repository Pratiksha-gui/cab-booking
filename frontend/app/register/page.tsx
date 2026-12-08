
"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { apiRequest } from "@/lib/api";

export default function RegisterPage() {
  const router = useRouter();

  const [form, setForm] = useState({
    name: "",
    email: "",
    phone: "",
    role: "rider",
    age: "",
    password: "",
    vehicle_number: "",
  });

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [addressProof, setAddressProof] = useState<File | null>(null);

  function handleChange(
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>
  ) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  async function handleSubmit(e: React.FormEvent) {
  e.preventDefault();
  setError("");

  if (form.role === "driver" && !addressProof) {
  setError("Address proof is required for drivers.");
  return;
  }

  if (addressProof && addressProof.size > 5 * 1024 * 1024) {
    setError("File size must not exceed 5 MB.");
    return;
  }

  setLoading(true);

  try {
    const payload = new FormData();

    payload.append("name", form.name);
    payload.append("email", form.email);
    payload.append("role", form.role);
    payload.append("password", form.password);

    if (form.phone) payload.append("phone", form.phone);
    if (form.age) payload.append("age", form.age);

    if (form.role === "driver") {
      payload.append(
        "vehicle_number",
        form.vehicle_number.trim().toUpperCase()
      );
    }
      if (addressProof) {
        payload.append("file", addressProof);
      }
    

    await apiRequest("/auth/register", {
      method: "POST",
      body: payload,
    });

    alert("Registration successful!");
    router.push("/login");
  } catch (err) {
    setError(
      err instanceof Error ? err.message : "Registration failed"
    );
  } finally {
    setLoading(false);
  }
}
  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-100 px-4 py-8">
      <form
        onSubmit={handleSubmit}
        className="w-full max-w-md space-y-4 rounded-xl bg-white p-8 shadow-lg"
      >
        <h1 className="text-center text-3xl font-bold text-gray-900">
          Create Account
        </h1>

        <input
          name="name"
          placeholder="Full Name"
          value={form.name}
          onChange={handleChange}
          required
          className="w-full rounded border border-gray-300 bg-white p-3 text-gray-900"
        />

        <input
          name="email"
          type="email"
          placeholder="Email"
          value={form.email}
          onChange={handleChange}
          required
          className="w-full rounded border border-gray-300 bg-white p-3 text-gray-900"
        />

        <input
          name="phone"
          placeholder="Phone Number"
          value={form.phone}
          onChange={handleChange}
          className="w-full rounded border border-gray-300 bg-white p-3 text-gray-900"
        />

        <select
          name="role"
          value={form.role}
          onChange={handleChange}
          className="w-full rounded border border-gray-300 bg-white p-3 text-gray-900"
        >
          <option value="rider">Rider</option>
          <option value="driver">Driver</option>
        </select>

        {form.role === "driver" && (
          <input
            name="vehicle_number"
            placeholder="Vehicle Number (e.g. KA-01-AB-1234)"
            value={form.vehicle_number}
            onChange={handleChange}
            required
            maxLength={20}
            className="w-full rounded border border-gray-300 bg-white p-3 text-gray-900"
          />
        )}
        {true && (
    <div className="space-y-2">
      <label className="block text-sm font-semibold text-gray-700">
      Address Proof Document
      </label>

      <input
        type="file"
        accept=".pdf,.jpg,.jpeg,.png"
        required
        onChange={(e) =>
          setAddressProof(e.target.files?.[0] || null)
        }
        className="w-full rounded border border-gray-300 p-3 text-gray-900"
      />

    <p className="text-xs text-gray-500">
      PDF, JPG or PNG. Maximum file size: 5 MB.
    </p>
    </div>
      )}
        <input
          name="age"
          type="number"
          placeholder="Age (Optional)"
          value={form.age}
          onChange={handleChange}
          className="w-full rounded border border-gray-300 bg-white p-3 text-gray-900"
        />

        <input
          name="password"
          type="password"
          placeholder="Password"
          value={form.password}
          onChange={handleChange}
          required
          className="w-full rounded border border-gray-300 bg-white p-3 text-gray-900"
        />

        {error && <p className="text-sm text-red-600">{error}</p>}

        <button
          type="submit"
          disabled={loading}
          className="w-full rounded bg-blue-600 p-3 font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
        >
          {loading ? "Registering..." : "Register"}
        </button>

        <p className="text-center text-sm text-gray-600">
          Already have an account?{" "}
          <a href="/login" className="text-blue-600 hover:underline">
            Login
          </a>
        </p>
      </form>
    </div>
  );
}
