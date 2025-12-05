package com.uva.cursos.repository;

import com.uva.cursos.entity.Curso;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface CursoRepository extends JpaRepository<Curso, Integer> {

    
    Optional<Curso> findByNombre(String nombre);

    
    void deleteByNombre(String nombre);
}
