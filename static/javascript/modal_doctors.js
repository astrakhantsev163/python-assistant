document.addEventListener('DOMContentLoaded', function () {
    // Модальное окно добавления и редактирования доктора
    const doctorModal = document.getElementById('modal-doctor');
    const doctorForm = document.getElementById('doctor-form');
    const doctorTitle = document.getElementById('doctor-modal-title');
    const doctorSubmit = document.getElementById('doctor-submit');
    const doctorIdInput = document.getElementById('doctor-id');
    const doctorFields = {
        full_name: document.getElementById('full_name'),
        specialization: document.getElementById('specialization'),
        price: document.getElementById('price'),
        address: document.getElementById('address'),
    };

    const doctorFieldsReady = Object.values(doctorFields).every(Boolean);

    if (doctorModal && doctorForm && doctorTitle && doctorSubmit && doctorIdInput && doctorFieldsReady) {
        function openDoctorForm(mode, data) {
            const isEdit = mode === 'edit';
            doctorTitle.textContent = isEdit ? 'Изменить доктора' : 'Новый доктор';
            doctorSubmit.textContent = isEdit ? 'Сохранить' : 'Добавить';
            doctorForm.action = isEdit ? '/doctors/update-doctor' : '/doctors/add-doctor';
            doctorIdInput.value = data.id || '';
            doctorFields.full_name.value = data.name || '';
            doctorFields.specialization.value = data.specialization || '';
            doctorFields.price.value = data.price || '';
            doctorFields.address.value = data.address || '';
            doctorModal.style.display = 'block';
        }

        const addDoctorBtn = document.getElementById('add-doctor');
        if (addDoctorBtn) {
            addDoctorBtn.addEventListener('click', function () {
                openDoctorForm('add', {});
            });
        }

        document.querySelectorAll('.edit-btn').forEach(function (button) {
            button.addEventListener('click', function () {
                openDoctorForm('edit', {
                    id: button.dataset.doctorId,
                    name: button.dataset.doctorName,
                    specialization: button.dataset.doctorSpecialization,
                    price: button.dataset.doctorPrice,
                    address: button.dataset.doctorAddress,
                });
            });
        });

        const doctorModalClose = doctorModal.querySelector('.close');
        if (doctorModalClose) {
            doctorModalClose.addEventListener('click', function () {
                doctorModal.style.display = 'none';
            });
        }

        doctorModal.addEventListener('click', function (event) {
            if (event.target === doctorModal) {
                doctorModal.style.display = 'none';
            }
        });
    }

    // Модальное окно удаления доктора
    const deleteModal = document.getElementById('delete-modal');
    if (!deleteModal) {
        return;
    }

    const deleteDoctorId = document.getElementById('delete-doctor-id');
    const deleteDoctorName = document.getElementById('delete-doctor-name');

    document.querySelectorAll('.close-btn').forEach(function (button) {
        button.addEventListener('click', function () {
            if (deleteDoctorId) {
                deleteDoctorId.value = button.dataset.doctorId || '';
            }
            if (deleteDoctorName) {
                deleteDoctorName.textContent = button.dataset.doctorName || '';
            }
            deleteModal.style.display = 'block';
        });
    });

    deleteModal.querySelectorAll('.close').forEach(function (element) {
        element.addEventListener('click', function () {
            deleteModal.style.display = 'none';
        });
    });

    deleteModal.addEventListener('click', function (event) {
        if (event.target === deleteModal) {
            deleteModal.style.display = 'none';
        }
    });
});
