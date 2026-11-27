import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link, useNavigate } from 'react-router';
import { AuthLayout } from '../components/AuthLayout.jsx';
import { Button, ErrorState, Field, Spinner, inputClass } from '../components/ui.jsx';
import { useAuth } from '../lib/auth.jsx';
import { useErrorText } from '../lib/useErrorText.js';

/**
 * Clinician sign-up. A clinician account can open patient records, so the server only creates it when the
 * hospital access code (CLINICIAN_SIGNUP_CODE on the server) is right. The code is never stored in the client.
 */
export default function ClinicianRegister() {
  const { t, i18n } = useTranslation();
  const errorText = useErrorText();
  const { registerClinician } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ fullName: '', phone: '', password: '', hospitalCode: '' });
  const [attempted, setAttempted] = useState(false);
  const [serverErrors, setServerErrors] = useState({});
  const [serverError, setServerError] = useState(null);
  const [busy, setBusy] = useState(false);
  const set = (key) => (event) => {
    setForm((f) => ({ ...f, [key]: event.target.value }));
    setServerErrors(({ [key]: _gone, ...rest }) => rest);
  };

  function check() {
    const next = {};
    for (const key of ['fullName', 'phone', 'password', 'hospitalCode']) {
      if (!form[key].trim()) next[key] = t('errors.required');
    }
    const digits = form.phone.replace(/\D/g, '').replace(/^(91|0)(?=\d{10}$)/, '');
    if (form.phone && !/^[6-9]\d{9}$/.test(digits)) next.phone = t('errors.phone');
    if (form.password && form.password.length < 8) next.password = t('errors.password');
    return next;
  }

  const errors = attempted ? { ...serverErrors, ...check() } : {};

  async function submit(event) {
    event.preventDefault();
    setAttempted(true);
    setServerError(null);
    setServerErrors({});
    if (Object.keys(check()).length) return;
    setBusy(true);
    try {
      await registerClinician({ ...form, preferredLanguage: i18n.language });
      navigate('/d', { replace: true });
    } catch (err) {
      setServerError(err);
      if (err.code === 'PHONE_TAKEN') setServerErrors({ phone: errorText(err) });
      else if (err.code === 'WRONG_HOSPITAL_CODE') setServerErrors({ hospitalCode: errorText(err) });
      else setServerErrors(err.fields ?? {});
      setBusy(false);
    }
  }

  const input = (key, props = {}) => (
    <input id={key} value={form[key]} onChange={set(key)} aria-invalid={Boolean(errors[key])} className={inputClass} {...props} />
  );

  return (
    <AuthLayout title={t('clinicianRegister.title')} subtitle={t('clinicianRegister.subtitle')}>
      <form onSubmit={submit} className="space-y-5" noValidate>
        <Field label={t('register.fullName')} htmlFor="fullName" error={errors.fullName}>
          {input('fullName', { autoComplete: 'name', placeholder: 'Dr. ' })}
        </Field>
        <Field label={t('register.phone')} htmlFor="phone" error={errors.phone}>
          {input('phone', { type: 'tel', inputMode: 'numeric', autoComplete: 'tel', placeholder: '98765 43210' })}
        </Field>
        <Field label={t('register.password')} htmlFor="password" hint={t('register.passwordHint')} error={errors.password}>
          {input('password', { type: 'password', autoComplete: 'new-password' })}
        </Field>
        <Field label={t('clinicianRegister.hospitalCode')} htmlFor="hospitalCode" hint={t('clinicianRegister.hospitalCodeHint')}
          error={errors.hospitalCode}>
          {input('hospitalCode', { autoComplete: 'off', spellCheck: false })}
        </Field>

        {serverError && !Object.keys(errors).length && <ErrorState message={errorText(serverError)} />}
        <Button type="submit" size="lg" className="w-full" disabled={busy}>
          {busy && <Spinner />} {t('clinicianRegister.submit')}
        </Button>
      </form>
      <p className="mt-6 text-center text-ink-soft">
        {t('register.haveAccount')}{' '}
        <Link to="/login" className="font-semibold text-ink underline decoration-haldi decoration-2 underline-offset-4">
          {t('register.login')}
        </Link>
      </p>
    </AuthLayout>
  );
}
