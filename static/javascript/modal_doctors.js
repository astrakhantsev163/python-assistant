document.addEventListener('DOMContentLoaded', function () {
    // Модальное окно добавления доктора
    const addDoctorModal = document.getElementById('modal-doctor');
    const addDoctorBtn = document.getElementById('add-doctor');

    if (addDoctorBtn && addDoctorModal) {
        addDoctorBtn.addEventListener('click', function () {
            addDoctorModal.style.display = 'block';
        });

        const addDoctorModalClose = addDoctorModal.querySelector('.close');
        if (addDoctorModalClose) {
            addDoctorModalClose.addEventListener('click', function () {
                addDoctorModal.style.display = 'none';
            });
        }

        addDoctorModal.addEventListener('click', function (event) {
            if (event.target === addDoctorModal) {
                addDoctorModal.style.display = 'none';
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
